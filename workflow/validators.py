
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

    unique_days = {
        item["days"] for item in windows
    }

    if len(unique_days) > 1:

        return [
            f"{item['source']}, Page {item['page']}: "
            f"{item['days']} calendar days"
            for item in windows
        ]

    return []


def validate_citations(citations, sources):

    def normalize(citation):

        citation = citation.strip().replace("\\_", "_")

        match = re.fullmatch(
            r"([a-zA-Z0-9_-]+\.pdf)\s*,?\s*"
            r"Page\s*(\d+)"
            r"(?:\s*,\s*[A-Z]{2,5}-\d+)?",
            citation,
            re.IGNORECASE
        )

        if not match:
            return None

        filename, page = match.groups()

        return f"{filename.lower()}, page {int(page)}"

    valid_sources = {
        normalize(source)
        for source in sources
    }

    valid_sources.discard(None)

    errors = []

    for citation in citations:

        normalized = normalize(citation)

        if normalized is None or normalized not in valid_sources:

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


def detect_unsupported_replacement(response):

    patterns = [

        r"\byou are eligible for (?:a )?free replacement\b",

        r"\b(?:we|productcare) will replace\b",

        r"\byou will receive (?:a )?(?:free )?replacement\b",

        r"\breplacement is guaranteed\b",

        r"\bguaranteed (?:free )?replacement\b",

        r"\byou qualify for (?:a )?free replacement\b",

        r"\bwe guarantee (?:a )?(?:free )?replacement\b",

        r"\byour replacement has been approved\b",

        r"\bwe will send you (?:a )?(?:free )?replacement\b"
    ]

    errors = []

    for pattern in patterns:

        if re.search(pattern, response, re.IGNORECASE):

            errors.append(
                "Unsupported replacement commitment detected."
            )

            break

    return errors
