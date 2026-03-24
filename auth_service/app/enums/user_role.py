"""User role enum — RBAC roles for Auto Forge platform.

Role capabilities (see docs/API_DOCUMENTATION.md for full details):

- Super Admin: Manages platform, plans; approves orgs; monitors system; audit logs
- Org Admin: Manages institute/company; creates recruiters/trainers; branding; assessments; analytics
- Recruiter: Creates assessments; invites candidates; reviews reports; shortlists
- Interviewer: Live interviews; reviews reports; notes and ratings
- Trainer: Practice tracks; assigns tests; views student progress
- Student/Candidate: Practices coding; attends tests; AI interview; resume; tracks performance
- Reviewer: Reviews assessments and candidate submissions
"""

from enum import Enum


class UserRole(str, Enum):
    """User roles for RBAC."""

    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    RECRUITER = "recruiter"
    INTERVIEWER = "interviewer"
    TRAINER = "trainer"
    STUDENT = "student"
    CANDIDATE = "candidate"
    REVIEWER = "reviewer"


# Org-level roles (for membership)
class OrgRole(str, Enum):
    """Organization membership roles."""

    MEMBER = "member"
    ADMIN = "admin"
    OWNER = "owner"
