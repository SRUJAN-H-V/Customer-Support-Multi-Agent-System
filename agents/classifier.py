
from crewai import Agent, Task
from pydantic import BaseModel
from typing import Literal
from agents.llm import get_llm


class TriageResult(BaseModel):

    category: Literal[
        "PRODUCT",
        "BILLING",
        "REFUND",
        "SUPPORT",
        "UNKNOWN"
    ]

    product: str

    issue_type: Literal[
        "CONNECTIVITY",
        "CHARGING",
        "POWER",
        "AUDIO",
        "PHYSICAL_DAMAGE",
        "WARRANTY",
        "GENERAL_PRODUCT",
        "BILLING",
        "REFUND",
        "UNKNOWN"
    ]

    severity: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
        "UNKNOWN"
    ]

    symptoms: list[str]
    warranty_requested: bool
    replacement_requested: bool
    reason: str


def create_classifier():

    return Agent(
        role="Triage Agent",
        goal=(
            "Classify customer enquiries and identify "
            "product issues and reported symptoms."
        ),
        backstory=(
            "You are a product support triage specialist "
            "at ProductCare responsible for understanding "
            "customer issues before troubleshooting."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
        max_iter=3
    )


def create_classification_task(agent):

    return Task(
        description="""
Customer enquiry:

{query}

ProductCare supports PC-100 wireless headphones
and related billing, refund and warranty enquiries.

Classify the enquiry into exactly one category:

PRODUCT - Product specifications and features.
BILLING - Payments, invoices and duplicate charges.
REFUND - Returns and refund eligibility.
SUPPORT - Troubleshooting, warranty and replacement.
UNKNOWN - Unrelated or unsupported enquiries.

Identify the issue type:

CONNECTIVITY - Bluetooth or pairing problems.
CHARGING - Charging problems.
POWER - Device not switching on.
AUDIO - Missing or intermittent audio.
PHYSICAL_DAMAGE - Drops or accidental damage.
WARRANTY - Warranty or replacement enquiries.
GENERAL_PRODUCT - Product specifications.
BILLING - Billing enquiries.
REFUND - Refund enquiries.
UNKNOWN - Unidentified or unsupported issues.

Severity guidance:

LOW - General information or administrative requests.
MEDIUM - Functional problems affecting normal usage.
HIGH - Physical damage or complete device failure.
UNKNOWN - Insufficient information.

Rules:

- ProductCare supports only PC-100 wireless headphones
  and associated billing, refund and warranty enquiries.

- If the customer explicitly mentions an unsupported
  product, such as a refrigerator, washing machine,
  television or smartphone:
  category MUST be UNKNOWN.
  issue_type MUST be UNKNOWN.
  severity MUST be UNKNOWN.
  product MUST identify the actual reported product.
  Do not classify it as SUPPORT.

- Never replace an explicitly mentioned unsupported
  product with PC-100.

- Generic headphone enquiries may be treated as
  PC-100 enquiries within the supported product scope.

- For billing or refund enquiries without a specified
  product, set product to NOT_SPECIFIED.

- Symptoms must contain only reported physical or
  functional problems.

- For general information, billing, refund or
  instructional questions without reported faults,
  return an empty symptoms list.

- General instructions and administrative enquiries
  should have LOW severity.

- Extract only information reported by the customer.
- Do not invent symptoms or technical causes.
- Use UNKNOWN when the issue cannot be identified.
- Identify whether warranty information is requested.
- Identify whether replacement is requested.
- Do not diagnose the cause.
- Do not promise repairs, refunds or replacements.
- Provide a short classification reason.

Return the structured triage result.

Return the structured triage result.
        """,

        expected_output=(
            "Structured triage result containing category, "
            "product, issue type, severity, symptoms, "
            "warranty request, replacement request and reason."
        ),

        agent=agent,
        output_pydantic=TriageResult
    )
