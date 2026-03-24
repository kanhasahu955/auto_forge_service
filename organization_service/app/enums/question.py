"""Question and assessment enums."""

from enum import Enum


class QuestionType(str, Enum):
    CODING = "CODING"
    MCQ = "MCQ"
    SQL = "SQL"


class AttemptStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    SUBMITTED = "SUBMITTED"
    EVALUATING = "EVALUATING"
    EVALUATED = "EVALUATED"
