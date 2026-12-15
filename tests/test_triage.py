
import json

from workflow.nodes import classify_node


def main():

    queries = [
        "My PC-100 headphones are not charging.",

        "My PC-100 headphones stopped working after "
        "I accidentally dropped them. Can I get a "
        "free replacement?",

        "How do I pair my Bluetooth headphones?",

        "How can I get a copy of my invoice?",

        "What is the refund period?",

        "How do I repair my refrigerator?"
    ]

    for query in queries:

        print("\n" + "=" * 60)
        print("CUSTOMER QUERY:", query)
        print("=" * 60)

        result = classify_node({
            "query": query
        })

        print(json.dumps(
            result["triage"],
            indent=4,
            ensure_ascii=False
        ))


if __name__ == "__main__":
    main()
