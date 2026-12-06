from crewai import Crew, Process

from agents.classifier import (
    create_classifier,
    create_classification_task
)

from agents.support_specialist import (
    create_support_specialist,
    create_support_task
)

from agents.policy_reviewer import (
    create_policy_reviewer,
    create_review_task
)

from rag.retriever import (
    retrieve_documents,
    format_context
)


def run_support_crew(query):

    # Retrieve document evidence
    documents = retrieve_documents(query, k=4)
    evidence = format_context(documents)

    # Create the three agents
    classifier = create_classifier()
    specialist = create_support_specialist()
    reviewer = create_policy_reviewer()

    # Create their tasks
    classification_task = create_classification_task(
        classifier
    )

    support_task = create_support_task(
        specialist,
        classification_task
    )

    review_task = create_review_task(
        reviewer,
        classification_task,
        support_task
    )

    # Coordinate the agents
    crew = Crew(
        agents=[
            classifier,
            specialist,
            reviewer
        ],
        tasks=[
            classification_task,
            support_task,
            review_task
        ],
        process=Process.sequential,
        verbose=True,
        memory=False
    )

    # Execute the crew
    result = crew.kickoff(
        inputs={
            "query": query,
            "evidence": evidence
        }
    )

    if result.pydantic is None:
        raise ValueError(
            "The reviewer did not return a valid structured result."
        )

    return {
        "query": query,
        "classification": classification_task.output.raw,
        "draft_response": support_task.output.raw,
        "evidence": evidence,
        "review": result.pydantic.model_dump(),
        "approval_status": "PENDING"
    }