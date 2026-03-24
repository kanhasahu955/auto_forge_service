"""REST routes — health, organizations, activities."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_config
from app.core.database import get_session
from app.core.logging_config import get_logger
from app.enums.activity import ActivityType
from app.models.activity import Activity
from app.models.organization import Organization
from app.schemas.activity import ActivityCreate, ActivityRead, ActivityUpdate
from app.schemas.organization import OrganizationCreate, OrganizationRead, OrganizationUpdate

from app.routes.org_flow import router as org_flow_router

cfg = get_config()
logger = get_logger("organization_service.routes")
router = APIRouter(prefix=cfg.api_prefix)


# ─── Health ───────────────────────────────────────────────────────────────────

@router.get("/health", summary="Health check", tags=["Health"])
async def health() -> dict:
    return {"status": "ok", "service": cfg.app_name}


@router.get("/status", summary="Connection status", tags=["Health"])
async def status() -> dict:
    from app.core.database import check_db_connected
    from app.core.redis_client import check_redis_connected

    db_ok, db_msg = await check_db_connected()
    redis_ok, redis_msg = await check_redis_connected()

    if not db_ok:
        logger.warning("connection_check", component="database", status="error", message=db_msg)
    if not redis_ok:
        logger.warning("connection_check", component="redis", status="error", message=redis_msg)

    return {
        "service": cfg.app_name,
        "database": {"status": "connected" if db_ok else "error", "message": None if db_ok else db_msg},
        "redis": {"status": "connected" if redis_ok else "error", "message": None if redis_ok else redis_msg},
    }


# ─── Organizations ────────────────────────────────────────────────────────────

@router.get("/", summary="List organizations", tags=["Organizations"])
async def list_orgs(
    session: AsyncSession = Depends(get_session),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> dict:
    r = await session.execute(select(func.count()).select_from(Organization))
    total = r.scalar() or 0
    result = await session.execute(
        select(Organization).offset(offset).limit(limit).order_by(Organization.id)
    )
    rows = result.scalars().all()
    return {
        "items": [OrganizationRead.model_validate(o) for o in rows],
        "total": total,
    }


@router.get("/by-slug/{slug}", summary="Get organization by slug", tags=["Organizations"])
async def get_org_by_slug(
    slug: str,
    session: AsyncSession = Depends(get_session),
) -> OrganizationRead:
    result = await session.execute(select(Organization).where(Organization.slug == slug))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return OrganizationRead.model_validate(org)


@router.get("/{org_id}", summary="Get organization", tags=["Organizations"])
async def get_org(
    org_id: str,
    session: AsyncSession = Depends(get_session),
) -> OrganizationRead:
    result = await session.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return OrganizationRead.model_validate(org)


@router.post("/", summary="Create organization", tags=["Organizations"])
async def create_org(
    body: OrganizationCreate,
    session: AsyncSession = Depends(get_session),
) -> OrganizationRead:
    org = Organization(
        name=body.name,
        slug=body.slug,
    )
    session.add(org)
    await session.flush()
    await session.refresh(org)
    return OrganizationRead.model_validate(org)


@router.patch("/{org_id}", summary="Update organization", tags=["Organizations"])
async def update_org(
    org_id: str,
    body: OrganizationUpdate,
    session: AsyncSession = Depends(get_session),
) -> OrganizationRead:
    result = await session.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    if body.name is not None:
        org.name = body.name
    if body.slug is not None:
        org.slug = body.slug
    await session.flush()
    await session.refresh(org)
    return OrganizationRead.model_validate(org)


@router.delete("/{org_id}", summary="Delete organization", tags=["Organizations"])
async def delete_org(
    org_id: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    await session.delete(org)
    return {"deleted": True, "id": org_id}


# ─── Activities (Practice, Assessment, Interview, Contest) ────────────────────

@router.get("/{org_id}/activities", summary="List activities for organization", tags=["Activities"])
async def list_activities(
    org_id: str,
    session: AsyncSession = Depends(get_session),
    type: ActivityType | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> dict:
    q = select(Activity).where(Activity.organization_id == org_id)
    if type:
        q = q.where(Activity.type == type)
    count_q = select(func.count()).select_from(q.subquery())
    r = await session.execute(count_q)
    total = r.scalar() or 0
    result = await session.execute(q.offset(offset).limit(limit).order_by(Activity.id))
    rows = result.scalars().all()
    return {
        "items": [ActivityRead.model_validate(a) for a in rows],
        "total": total,
    }


@router.get("/{org_id}/activities/{activity_id}", summary="Get activity", tags=["Activities"])
async def get_activity(
    org_id: str,
    activity_id: int,
    session: AsyncSession = Depends(get_session),
) -> ActivityRead:
    result = await session.execute(
        select(Activity).where(
            Activity.id == activity_id,
            Activity.organization_id == org_id,
        )
    )
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return ActivityRead.model_validate(activity)


@router.post("/{org_id}/activities", summary="Create activity", tags=["Activities"])
async def create_activity(
    org_id: str,
    body: ActivityCreate,
    session: AsyncSession = Depends(get_session),
) -> ActivityRead:
    if body.organization_id != org_id:
        raise HTTPException(status_code=400, detail="organization_id mismatch")
    activity = Activity(
        organization_id=body.organization_id,
        type=body.type,
        name=body.name,
        slug=body.slug,
        status=body.status,
    )
    session.add(activity)
    await session.flush()
    await session.refresh(activity)
    return ActivityRead.model_validate(activity)


@router.patch("/{org_id}/activities/{activity_id}", summary="Update activity", tags=["Activities"])
async def update_activity(
    org_id: str,
    activity_id: int,
    body: ActivityUpdate,
    session: AsyncSession = Depends(get_session),
) -> ActivityRead:
    result = await session.execute(
        select(Activity).where(
            Activity.id == activity_id,
            Activity.organization_id == org_id,
        )
    )
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    if body.name is not None:
        activity.name = body.name
    if body.slug is not None:
        activity.slug = body.slug
    if body.status is not None:
        activity.status = body.status
    await session.flush()
    await session.refresh(activity)
    return ActivityRead.model_validate(activity)


@router.delete("/{org_id}/activities/{activity_id}", summary="Delete activity", tags=["Activities"])
async def delete_activity(
    org_id: str,
    activity_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(
        select(Activity).where(
            Activity.id == activity_id,
            Activity.organization_id == org_id,
        )
    )
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    await session.delete(activity)
    return {"deleted": True, "id": activity_id}


# Include org flow routes (members, assessments, questions, invitations, attempts)
router.include_router(org_flow_router)
