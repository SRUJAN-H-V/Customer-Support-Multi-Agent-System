import json

from a2a_service.client import (
    discover_agent,
    request_policy_analysis
)

from rag.retriever import (
    retrieve_documents,
    format_context
)


def main():

    print("=" * 60)
    print("ProductCare-AI - A2A Communication Test")
    print("=" * 60)

    card = discover_agent()

    print("\nDISCOVERED AGENT")
    print(card["name"])

    print("\nAGENT URL")
    print(card["url"])

    print("\nAGENT SKILLS")

    for skill in card["skills"]:
        print("-", skill["name"])

    query = "What is the refund period?"

    documents = retrieve_documents(query, k=4)

    evidence = format_context(documents)

    print("\nSending A2A request...")

    result = request_policy_analysis(
        query=query,
        category="REFUND",
        evidence=evidence,
        draft="Customers can request refunds within 7 days."
    )

    print("\nA2A RESPONSE")

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))


if __name__ == "__main__":
    main()