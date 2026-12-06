from typing import Literal

from crewai import Agent, Task
from pydantic import BaseModel

from agents.llm import get_llm


class ReviewResult(BaseModel):
    status: Literal["PASS", "ESCALATE"]
    reason: str
    conflicts: list[str]
    violations: list[str]
    final_response: str
    citations: list[str]


def create_policy_reviewer():
    return Agent(
        role="Policy Reviewer",
        goal="Detect unsupported claims and policy conflicts.",
        backstory="You strictly verify customer responses against evidence.",
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
        max_iter=2
    )


def create_review_task(
    agent,
    classification_task,
    support_task
):
    return Task(
        description="""
Original customer question:
{query}

Document evidence:
{evidence}

Review the Support Specialist's draft.

Rules:
- Check whether the draft answers the exact question.
- Remove unrelated information.
- Remove claims not supported by the evidence.
- Correct errors using the retrieved documents.
- Check for conflicting policies relevant to the question.
- Never choose between conflicting policies without authority.
- Never promise refunds before verification.
- Cite exact PDF filenames and page numbers.

Return PASS only if the final response is fully supported,
relevant and free of unresolved conflicts.

Return ESCALATE if:
- Evidence is insufficient.
- Relevant policies conflict without a resolution.
- Unsupported claims cannot be corrected.

Record detected conflicts and violations.
For escalated cases, state that supervisor review is required.

Keep final_response under 150 words.
PASS does not mean human approval.
        """,
        expected_output=(
            "Structured review containing status, reason, "
            "conflicts, violations, final_response and citations."
        ),
        agent=agent,
        context=[classification_task, support_task],
        output_pydantic=ReviewResult
    )