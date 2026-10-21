from enum import Enum
from typing import Set

class JobStage(str, Enum):
    RECEIVED = "RECEIVED"
    VALIDATING = "VALIDATING"
    MEMORY_RETRIEVAL = "MEMORY_RETRIEVAL"
    ANALYZING = "ANALYZING"
    PATCH_PROPOSED = "PATCH_PROPOSED"
    PATCH_VALIDATION = "PATCH_VALIDATION"
    TESTING = "TESTING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"
    COMPLETED = "COMPLETED"
    UNRESOLVED = "UNRESOLVED"
    CANCELLED = "CANCELLED"

class StateMachineError(Exception):
    pass

# Permitted state transitions
PERMITTED_TRANSITIONS = {
    JobStage.RECEIVED: {JobStage.VALIDATING, JobStage.CANCELLED},
    JobStage.VALIDATING: {JobStage.MEMORY_RETRIEVAL, JobStage.FAILED, JobStage.CANCELLED},
    JobStage.MEMORY_RETRIEVAL: {JobStage.ANALYZING, JobStage.CANCELLED},
    JobStage.ANALYZING: {JobStage.PATCH_PROPOSED, JobStage.FAILED, JobStage.CANCELLED},
    JobStage.PATCH_PROPOSED: {JobStage.PATCH_VALIDATION, JobStage.CANCELLED},
    JobStage.PATCH_VALIDATION: {JobStage.TESTING, JobStage.FAILED, JobStage.RETRYING, JobStage.CANCELLED},
    JobStage.TESTING: {JobStage.PASSED, JobStage.FAILED, JobStage.CANCELLED},
    JobStage.PASSED: {JobStage.COMPLETED},
    JobStage.FAILED: {JobStage.RETRYING, JobStage.UNRESOLVED},
    JobStage.RETRYING: {JobStage.ANALYZING, JobStage.UNRESOLVED, JobStage.CANCELLED},
    JobStage.COMPLETED: set(),
    JobStage.UNRESOLVED: set(),
    JobStage.CANCELLED: set(),
}

def validate_transition(current_stage: JobStage, next_stage: JobStage) -> None:
    """Validates that a transition between job stages is permitted."""
    allowed = PERMITTED_TRANSITIONS.get(current_stage, set())
    if next_stage not in allowed:
        raise StateMachineError(
            f"Invalid state transition: cannot move from {current_stage.value} to {next_stage.value}"
        )
