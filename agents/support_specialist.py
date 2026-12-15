
from crewai import Agent, Task
from pydantic import BaseModel
from typing import Literal

from agents.llm import get_llm


class TroubleshootingResult(BaseModel):

    issue_summary: str

    possible_causes: list[str]

    troubleshooting_steps: list[str]

    warranty_assessment: str

    inspection_required: bool

    resolution_status: Literal[
        "SOLUTION_AVAILABLE",
        "INSPECTION_REQUIRED",
        "INSUFFICIENT_EVIDENCE",
        "INFORMATION_ONLY"
    ]

    citations: list[str]

    draft_response: str


def create_support_specialist():

    return Agent(
        role="Troubleshooting Agent",

        goal=(
            "Diagnose reported product issues and "
            "recommend evidence-based solutions."
        ),

        backstory=(
            "You are a ProductCare technical support "
            "specialist responsible for troubleshooting "
            "PC-100 wireless headphones using official "
            "product manuals, FAQs and warranty policies."
        ),

        llm=get_llm(),

        verbose=False,

        allow_delegation=False,

        max_iter=2
    )


def create_support_task(agent, classification_task):

    return Task(

        description="""
Customer enquiry:

{query}

Document evidence:

{evidence}

Rules:

- Use only relevant document evidence.
- Identify the reported issue.
- Do not invent technical causes.
- Recommend only documented troubleshooting steps.
- Do not claim that a repair will definitely succeed.
- Do not recommend opening the headphones.
- Never guarantee a free repair or replacement.
- Never guarantee an unverified refund.
- Request inspection when necessary.
- Escalate unsupported products and missing evidence.
- Report relevant policy conflicts.
- Cite exact PDF filenames and page numbers.
- Answer billing and general product questions
  directly when supported by evidence.
- Keep the customer response concise.

Return only the customer response draft.
        """,

        expected_output=(
            "An evidence-based customer response "
            "with accurate citations."
        ),

        agent=agent,

        context=[classification_task]
    )
