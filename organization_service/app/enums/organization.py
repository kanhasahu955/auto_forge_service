"""Organization type and status enums."""

from enum import Enum


class OrgType(str, Enum):
    INDIVIDUAL = "INDIVIDUAL"
    INSTITUTE = "INSTITUTE"
    COLLEGE = "COLLEGE"
    COMPANY = "COMPANY"


class OrgStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"
