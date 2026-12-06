import re


def detect_refund_conflicts(documents):
    windows = []

    for doc in documents:
        text = " ".join(doc.page_content.split())

        matches = re.findall(
            r"request a refund within (\d+) calendar days",
            text,
            re.IGNORECASE
        )

        for days in matches:
            windows.append({
                "days": int(days),
                "source": doc.metadata["source"],
                "page": doc.metadata["page"]
            })

    unique_days = {item["days"] for item in windows}

    if len(unique_days) > 1:
        return [
            f"{item['source']}, Page {item['page']}: "
            f"{item['days']} calendar days"
            for item in windows
        ]

    return []


def validate_citations(citations, sources):
    valid_sources = {
        source.strip().lower()
        for source in sources
    }

    errors = []

    for citation in citations:
        if citation.strip().lower() not in valid_sources:
            errors.append(
                f"Unverified citation: {citation}"
            )

    return errors


def remove_duplicate_citations(citations):
    return list(dict.fromkeys(citations))

def validate_response_citations(response, sources):

    response = response.replace("\\_", "_")

    citations = re.findall(
        r"([a-zA-Z0-9_-]+\.pdf)\s*,?\s*Page\s*(\d+)",
        response,
        re.IGNORECASE
    )

    extracted = [
        f"{filename}, Page {page}"
        for filename, page in citations
    ]

    return validate_citations(extracted, sources)