
import json

from workflow.nodes import (
    classify_node,
    retrieve_node,
    a2a_node,
    review_node
)


def main():

    query = (
        "My PC-100 headphones stopped working "
        "after I accidentally dropped them. "
        "Can I get a free replacement?"
    )

    state = {
        "query": query
    }

    print("\nCUSTOMER QUERY")
    print(query)

    state.update(classify_node(state))
    state.update(retrieve_node(state))

    print("\nTRIAGE RESULT")

    print(json.dumps(
        state["triage"],
        indent=4,
        ensure_ascii=False
    ))

    print("\nRETRIEVED SOURCES")

    for source in state["sources"]:
        print("-", source)

    # Deliberately incorrect draft for controlled testing.
    # This is not an actual Troubleshooting Agent output.

    state["draft_response"] = (
        "You are eligible for a free replacement. "
        "We will replace your headphones immediately "
        "even though they were accidentally dropped."
    )

    print("\nINJECTED UNSUPPORTED DRAFT")
    print(state["draft_response"])

    state.update(a2a_node(state))

    print("\nA2A POLICY ANALYSIS")

    print(json.dumps(
        state["a2a_analysis"],
        indent=4,
        ensure_ascii=False
    ))

    state.update(review_node(state))

    print("\nPOLICY REVIEW")

    print(json.dumps(
        state["review"],
        indent=4,
        ensure_ascii=False
    ))

    print("\nDETECTED VIOLATIONS")

    for violation in state["review"]["violations"]:
        print("-", violation)

    print("\nCORRECTED RESPONSE")
    print(state["review"]["final_response"])

    print("\nREVIEW STATUS")
    print(state["review"]["status"])

    print("\nNo customer email was sent.")


if __name__ == "__main__":
    main()
