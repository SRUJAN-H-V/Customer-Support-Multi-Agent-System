
import json

from workflow.nodes import (
    classify_node,
    retrieve_node,
    support_node
)


def main():

    queries = [
        "My PC-100 headphones are not charging.",

        "How do I pair my Bluetooth headphones?",

        "My PC-100 headphones stopped working after "
        "I accidentally dropped them. Can I get a "
        "free replacement?",

        "How can I get a copy of my invoice?",

        "How do I repair my refrigerator?"
    ]

    for query in queries:

        print("\n" + "=" * 60)
        print("CUSTOMER QUERY:", query)
        print("=" * 60)

        state = {
            "query": query
        }

        state.update(classify_node(state))

        print("\nTRIAGE RESULT")

        print(json.dumps(
            state["triage"],
            indent=4,
            ensure_ascii=False
        ))

        state.update(retrieve_node(state))

        print("\nRETRIEVED SOURCES")

        for source in state["sources"]:
            print("-", source)

        state.update(support_node(state))

        print("\nDIAGNOSTIC REPORT")

        print(json.dumps(
            state["diagnosis"],
            indent=4,
            ensure_ascii=False
        ))

        print("\nCUSTOMER RESPONSE DRAFT")
        print(state["draft_response"])


if __name__ == "__main__":
    main()
