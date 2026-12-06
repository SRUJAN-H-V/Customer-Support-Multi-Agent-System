import json

from agents.crew import run_support_crew


def main():

    print("=" * 60)
    print("ProductCare-AI - Multi-Agent Customer Support")
    print("=" * 60)

    while True:

        query = input("\nEnter customer enquiry (or exit): ")

        if query.strip().lower() == "exit":
            break

        if not query.strip():
            continue

        try:
            result = run_support_crew(query)

            print("\n" + "=" * 60)
            print("CLASSIFICATION")
            print("=" * 60)
            print(result["classification"])

            print("\n" + "=" * 60)
            print("SUPPORT SPECIALIST DRAFT")
            print("=" * 60)
            print(result["draft_response"])

            print("\n" + "=" * 60)
            print("POLICY REVIEW")
            print("=" * 60)

            print(
                json.dumps(
                    result["review"],
                    indent=4,
                    ensure_ascii=False
                )
            )

            print(
                "\nHuman Approval:",
                result["approval_status"]
            )

        except Exception as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()