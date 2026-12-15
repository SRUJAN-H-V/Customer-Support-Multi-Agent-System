import json

from workflow.graph import run_workflow


def main():

    print("=" * 60)
    print("ProductCare-AI - LangGraph Workflow")
    print("=" * 60)

    while True:

        query = input(
            "\nEnter customer enquiry (or exit): "
        ).strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        try:

            result = run_workflow(query)

            print("\nTRIAGE RESULT")
            print(json.dumps(
                result.get("triage", {}),
                indent=4,
                ensure_ascii=False
            ))

            print("\nDIAGNOSTIC REPORT")
            print(json.dumps(
                result.get("diagnosis", {}),
                indent=4,
                ensure_ascii=False
            ))

            print("\nCATEGORY")
            print(result["category"])

            print("\nEXECUTION PATH")

            print(
                " -> ".join(result["execution_path"])
            )

            print("\nRETRIEVED SOURCES")

            for source in result["sources"]:
                print("-", source)

            print("\nSUPPORT SPECIALIST DRAFT")
            print(result["draft_response"])
            print("\nA2A POLICY SPECIALIST")

            print(json.dumps(
                result.get("a2a_analysis", {}),
                indent=4,
                ensure_ascii=False
            ))

            print("\nPOLICY REVIEW")

            print(json.dumps(
                result["review"],
                indent=4,
                ensure_ascii=False
            ))

            print("\nDETECTED CONFLICTS")

            print(json.dumps(
                result["conflicts"],
                indent=4
            ))

            print("\nVALIDATION ERRORS")

            print(json.dumps(
                result["validation_errors"],
                indent=4
            ))

            print("\nFINAL RESPONSE")
            print(result["final_response"])

            print("\nFINAL STATUS:", result["status"])

            print(
                "HUMAN APPROVAL:",
                result["approval_status"]
            )

        except Exception as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()