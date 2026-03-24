"""GraphQL mutations."""

import strawberry

from app.enums.user_role import UserRole
from app.graphql_config.context import GraphQLContext
from app.graphql_config.types import (
    LoginInput,
    RegisterInput,
    RefreshTokenInput,
    TokenPayload,
    UserType,
)
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.auth_service import AuthService

_auth_service = AuthService()


@strawberry.type(description="Root Mutation")
class Mutation:
    @strawberry.mutation(description="Sign up - create new user with role (student, candidate, recruiter, etc.)")
    async def register(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: RegisterInput,
    ) -> UserType:
        req = RegisterRequest(
            email=input.email,
            password=input.password,
            name=input.name,
            role=UserRole(input.role.value),
        )
        user = await _auth_service.register_user(info.context.session, req)
        return UserType.from_db(user)

    @strawberry.mutation(description="Log in - authenticate and receive access + refresh tokens")
    async def login(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: LoginInput,
    ) -> TokenPayload:
        req = LoginRequest(email=input.email, password=input.password)
        _, token = await _auth_service.authenticate_user(info.context.session, req)
        return TokenPayload(
            access_token=token.access_token,
            refresh_token=token.refresh_token,
            token_type=token.token_type,
            expires_in=token.expires_in,
            refresh_expires_in=token.refresh_expires_in,
        )

    @strawberry.mutation(description="Refresh tokens using refresh_token. No auth required.")
    async def refresh_token(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: RefreshTokenInput,
    ) -> TokenPayload:
        _, token = await _auth_service.refresh_by_token(
            info.context.session, input.refresh_token
        )
        return TokenPayload(
            access_token=token.access_token,
            refresh_token=token.refresh_token,
            token_type=token.token_type,
            expires_in=token.expires_in,
            refresh_expires_in=token.refresh_expires_in,
        )

    @strawberry.mutation(description="Refresh tokens using current Bearer. Returns new access + refresh.")
    async def refresh(self, info: strawberry.Info[GraphQLContext, None]) -> TokenPayload:
        user = info.context.user
        if user is None:
            from app.core.security import get_token_from_request
            from app.utils.security import TokenManager
            from app.enums.token_type import TokenType
            from sqlalchemy import select
            from app.models.user import User
            from app.exceptions.auth import NotAuthenticatedError, InvalidTokenError

            token = get_token_from_request(info.context.request)
            if not token:
                raise NotAuthenticatedError()
            user_id = TokenManager().decode(token, TokenType.ACCESS)
            if not user_id:
                raise InvalidTokenError()
            result = await info.context.session.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            if not user or not user.is_active:
                raise InvalidTokenError()
        token_resp = _auth_service.create_token_response(user)
        return TokenPayload(
            access_token=token_resp.access_token,
            refresh_token=token_resp.refresh_token,
            token_type=token_resp.token_type,
            expires_in=token_resp.expires_in,
            refresh_expires_in=token_resp.refresh_expires_in,
        )
