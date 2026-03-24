"""Activity type and status enums — Practice, Assessment, Interview, Contest."""

from enum import Enum


class ActivityType(str, Enum):
    PRACTICE = "PRACTICE"
    ASSESSMENT = "ASSESSMENT"
    INTERVIEW = "INTERVIEW"
    CONTEST = "CONTEST"


class ActivityStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    DRAFT = "DRAFT"
