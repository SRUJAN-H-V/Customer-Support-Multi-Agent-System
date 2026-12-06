import re

from crewai import Agent, Task, Crew, Process

from agents.classifier import (
    create_classifier,
    create_classification_task
)

from agents.support_specialist import (
    create_support_specialist
)

from agents.policy_reviewer import (
    create_policy_reviewer,
    ReviewResult
)

from rag.retriever import (
    retrieve_documents,
    format_context
)

from workflow.state import SupportState

from workflow.validators import (
    detect_refund_conflicts,
    validate_citations,
    remove_duplicate_citations,
    validate_response_citations
)


def record_step(state, name):
    print(f"[LangGraph] {name}")

    return state.get("execution_path", []) + [name]


def run_agent(agent, task, inputs):
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
        memory=False,
        tracing=False
    )

    return crew.kickoff(inputs=inputs)


# Node 1: Query Classification

def classify_node(state: SupportState):

    path = record_step(state, "Query Classifier")

    agent = create_classifier()
    task = create_classification_task(agent)

    result = run_agent(
        agent,
        task,
        {"query": state["query"]}
    )

    classification = result.raw

    match = re.search(
        r"^\s*(?:Category:\s*)?"
        r"(PRODUCT|BILLING|REFUND|SUPPORT|UNKNOWN)\b",
        classification,
        re.IGNORECASE | re.MULTILINE
    )

    category = match.group(1).upper() if match else "UNKNOWN"

    return {
        "category": category,
        "classification": classification,
        "execution_path": path
    }


# Node 2: RAG Retrieval

def retrieve_node(state: SupportState):

    path = record_step(state, "RAG Retrieval")

    documents = retrieve_documents(
        state["query"],
        k=4
    )

    evidence = format_context(documents)

    sources = [
        f"{doc.metadata['source']}, "
        f"Page {doc.metadata['page']}"
        for doc in documents
    ]

    conflicts = []

    if state["category"] == "REFUND":
        conflicts = detect_refund_conflicts(documents)

    return {
        "evidence": evidence,
        "sources": list(dict.fromkeys(sources)),
        "conflicts": conflicts,
        "execution_path": path
    }


# Node 3: Support Specialist

def support_node(state: SupportState):

    path = record_step(state, "Support Specialist")

    agent = create_support_specialist()

    task = Task(
        description="""
Customer question:
{query}

Classification:
{category}

Retrieved evidence:
{evidence}

Detected policy conflicts:
{conflicts}

Answer the exact question using only relevant evidence.

Rules:
- Never invent information.
- Cite exact PDF filenames and page numbers.
- Ignore unrelated passages.
- Report all relevant conflicting policies.
- Never select one conflicting policy as authoritative.
- If evidence is insufficient, request supervisor review.
- Keep the answer under 150 words.

Return only the customer response draft.
        """,
        expected_output=(
            "A concise evidence-based customer response."
        ),
        agent=agent
    )

    result = run_agent(
        agent,
        task,
        {
            "query": state["query"],
            "category": state["category"],
            "evidence": state["evidence"],
            "conflicts": "\n".join(state["conflicts"])
            or "None detected"
        }
    )

    return {
        "draft_response": result.raw,
        "execution_path": path
    }


# Node 4: Policy Reviewer

def review_node(state: SupportState):

    path = record_step(state, "Policy Reviewer")

    agent = create_policy_reviewer()

    task = Task(
        description="""
Original customer question:
{query}

Classification:
{category}

Support Specialist draft:
{draft}

Document evidence:
{evidence}

Detected conflicts:
{conflicts}

Verify the draft against the evidence.

Rules:
- Check relevance and factual accuracy.
- Remove unsupported information.
- Verify every citation.
- Correct errors using document evidence.
- Never guarantee an unverified refund.
- Never resolve a policy conflict without authority.
- ESCALATE if evidence is missing.
- ESCALATE if relevant conflicts remain unresolved.
- PASS only when the corrected answer is supported.

Keep the final response concise.
PASS does not constitute human approval.
        """,
        expected_output=(
            "Structured review with status, reason, conflicts, "
            "violations, final_response and citations."
        ),
        agent=agent,
        output_pydantic=ReviewResult
    )

    result = run_agent(
        agent,
        task,
        {
            "query": state["query"],
            "category": state["category"],
            "draft": state["draft_response"],
            "evidence": state["evidence"],
            "conflicts": "\n".join(state["conflicts"])
            or "None detected"
        }
    )

    if result.pydantic is None:
        review = {
            "status": "ESCALATE",
            "reason": "Invalid structured reviewer output.",
            "conflicts": [],
            "violations": ["Review format validation failed."],
            "final_response": "Supervisor review is required.",
            "citations": []
        }
    else:
        review = result.pydantic.model_dump()

    return {
        "review": review,
        "execution_path": path
    }


# Node 5: Evidence Validation

def validate_node(state: SupportState):

    path = record_step(state, "Evidence Validation")

    review = dict(state["review"])

    review["citations"] = remove_duplicate_citations(
        review.get("citations", [])
    )

    errors = validate_citations(
        review["citations"],
        state["sources"]
    )

    errors.extend(
    validate_response_citations(
        review["final_response"],
        state["sources"]
        )
    )

    errors = list(dict.fromkeys(errors))

    if not state["evidence"].strip():
        errors.append("No document evidence found.")

    if state["category"] == "UNKNOWN":
        errors.append("Unsupported customer enquiry.")

    if (
        review["status"] == "PASS"
        and not review["citations"]
    ):
        errors.append("Approved draft contains no citations.")

    if not review["final_response"].strip():
        errors.append("Empty customer response.")

    if state["conflicts"]:
        errors.append("Unresolved refund policy conflict.")

    status = review["status"]

    if errors or review.get("conflicts"):
        status = "ESCALATE"

    return {
        "review": review,
        "status": status,
        "validation_errors": errors,
        "execution_path": path
    }


# Node 6: Prepare Validated Response

def pass_node(state: SupportState):

    path = record_step(state, "Validated Response")

    return {
        "final_response": state["review"]["final_response"],
        "execution_path": path
    }


# Node 7: Escalation

def escalate_node(state: SupportState):

    path = record_step(state, "Escalation")

    if state["conflicts"]:

        details = "\n".join(
            f"- {conflict}"
            for conflict in state["conflicts"]
        )

        response = (
            "Our documents contain conflicting refund periods:\n"
            f"{details}\n\n"
            "Supervisor review is required before we can "
            "confirm the applicable refund period."
        )

    else:

        response = (
            "We are unable to confirm a reliable answer "
            "using the available information. "
            "Your enquiry requires supervisor review."
        )

    return {
        "final_response": response,
        "execution_path": path
    }


# Node 8: Human Approval Preparation

def approval_node(state: SupportState):

    path = record_step(state, "Pending Human Approval")

    return {
        "approval_status": "PENDING",
        "execution_path": path
    }