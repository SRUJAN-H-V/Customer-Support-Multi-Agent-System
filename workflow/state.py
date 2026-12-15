
from typing import TypedDict


class SupportState(TypedDict, total=False):

    query: str

    category: str
    classification: str

    triage: dict
    diagnosis: dict

    evidence: str
    sources: list[str]

    draft_response: str

    a2a_analysis: dict
    a2a_status: str

    review: dict

    conflicts: list[str]
    validation_errors: list[str]

    final_response: str

    status: str
    approval_status: str

    execution_path: list[str]
