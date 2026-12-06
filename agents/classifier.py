from crewai import Agent, Task
from agents.llm import get_llm


def create_classifier():
    return Agent(
        role="Query Classifier",
        goal="Classify customer enquiries accurately.",
        backstory=(
            "You are a customer support classification "
            "specialist at ProductCare."
        ),
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
        max_iter=3
    )


def create_classification_task(agent):
    return Task(
        description="""
        Classify the following customer enquiry:

        {query}

        Choose exactly one category:

        PRODUCT - Product specifications and features.
        BILLING - Payments, invoices and duplicate charges.
        REFUND - Returns, refunds and refund eligibility.
        SUPPORT - Troubleshooting and technical assistance.
        UNKNOWN - Unrelated or unsupported enquiries.

        Provide the category and a short reason.
        Do not answer the customer enquiry.
        """,
        expected_output=(
            "Category and a short classification reason."
        ),
        agent=agent
    )