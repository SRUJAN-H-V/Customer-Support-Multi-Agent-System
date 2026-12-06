from rag.retriever import (
    retrieve_documents,
    format_context
)


def test_query(query):
    print("\n" + "=" * 60)
    print("Customer Query:", query)
    print("=" * 60)

    documents = retrieve_documents(query, k=4)

    if not documents:
        print("No relevant documents found.")
        return

    print(format_context(documents))


if __name__ == "__main__":
    queries = [
        "How do I pair my Bluetooth headphones?",
        "What is the refund period?",
        "How can I get a copy of my invoice?",
        "What should I do if I am charged twice?"
    ]

    for query in queries:
        test_query(query)

    while True:
        query = input(
            "\nEnter a customer query (or exit): "
        )

        if query.lower().strip() == "exit":
            break

        if query.strip():
            test_query(query)