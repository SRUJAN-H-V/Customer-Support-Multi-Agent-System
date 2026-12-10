from langgraph.graph import StateGraph, START, END

from workflow.state import SupportState

from workflow.nodes import (
    classify_node,
    retrieve_node,
    support_node,
    a2a_node,
    review_node,
    validate_node,
    pass_node,
    escalate_node,
    approval_node
)


def route_after_validation(state: SupportState):

    if state["status"] == "PASS":
        return "pass"

    return "escalate"


def build_graph():

    graph = StateGraph(SupportState)

    graph.add_node("classifier", classify_node)
    graph.add_node("retrieval", retrieve_node)
    graph.add_node("support", support_node)

    graph.add_node("a2a", a2a_node)

    graph.add_node("reviewer", review_node)
    graph.add_node("validation", validate_node)
    graph.add_node("pass", pass_node)
    graph.add_node("escalate", escalate_node)
    graph.add_node("approval", approval_node)

    graph.add_edge(START, "classifier")
    graph.add_edge("classifier", "retrieval")
    graph.add_edge("retrieval", "support")

    graph.add_edge("support", "a2a")
    graph.add_edge("a2a", "reviewer")

    graph.add_edge("reviewer", "validation")

    graph.add_conditional_edges(
        "validation",
        route_after_validation,
        {
            "pass": "pass",
            "escalate": "escalate"
        }
    )

    graph.add_edge("pass", "approval")
    graph.add_edge("escalate", "approval")
    graph.add_edge("approval", END)

    return graph.compile()


support_graph = build_graph()


def run_workflow(query):

    return support_graph.invoke({
        "query": query,
        "execution_path": [],
        "approval_status": "PENDING"
    })