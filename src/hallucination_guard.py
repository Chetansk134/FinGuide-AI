
import math
import re


# Provisional threshold calibrated from current retrieval tests.
# Lower Chroma distances generally indicate greater similarity.
MAX_DISTANCE = 1.2


def check_relevance(results, max_distance=MAX_DISTANCE):
    """
    Check whether retrieved document chunks are sufficiently
    similar to the user's question.

    Returns relevance status, best distance, and reason.
    """

    if not results:
        return {
            "is_relevant": False,
            "best_distance": None,
            "reason": "No documents were retrieved."
        }

    if not isinstance(max_distance, (int, float)):
        return {
            "is_relevant": False,
            "best_distance": None,
            "reason": "Invalid relevance threshold."
        }

    if not math.isfinite(max_distance) or max_distance < 0:
        return {
            "is_relevant": False,
            "best_distance": None,
            "reason": "Invalid relevance threshold."
        }

    distances = []

    for item in results:
        try:
            if not isinstance(item, (tuple, list)) or len(item) != 2:
                continue

            distance = float(item[1])

            if math.isfinite(distance) and distance >= 0:
                distances.append(distance)

        except (TypeError, ValueError, OverflowError):
            continue

    if not distances:
        return {
            "is_relevant": False,
            "best_distance": None,
            "reason": "No valid retrieval distances were found."
        }

    best_distance = min(distances)

    is_relevant = best_distance <= max_distance

    if is_relevant:
        reason = "Relevant financial document content was found."
    else:
        reason = (
            "The retrieved documents are not sufficiently "
            "similar to the question."
        )

    return {
        "is_relevant": is_relevant,
        "best_distance": best_distance,
        "reason": reason
    }


def validate_citations(answer, sources):
    """
    Validate citations against the retrieved document sources.

    Expected citation format:
    [SOURCE: filename.pdf | PAGE: 4]

    Multiple pages are supported:
    [SOURCE: filename.pdf | PAGE: 4, 5]

    This validates citation references, not the factual
    correctness of every statement in the answer.
    """

    if not isinstance(answer, str) or not answer.strip():
        return {
            "is_valid": False,
            "invalid_citations": [],
            "reason": "The generated answer is empty or invalid."
        }

    if not isinstance(sources, (list, tuple)) or not sources:
        return {
            "is_valid": False,
            "invalid_citations": [],
            "reason": "No retrieved sources are available for validation."
        }

    allowed_citations = set()

    for item in sources:
        if not isinstance(item, dict):
            continue

        filename = item.get("source")
        page = item.get("page")

        if not isinstance(filename, str) or not filename.strip():
            continue

        try:
            page_number = int(page)

            if page_number <= 0:
                continue

            allowed_citations.add(
                (filename.strip(), page_number)
            )

        except (TypeError, ValueError, OverflowError):
            continue

    citation_blocks = re.findall(
        r"\[SOURCE:[^\]]*\]",
        answer,
        re.IGNORECASE
    )

    invalid_citations = []
    valid_match_count = 0

    citation_pattern = re.compile(
        r"^\[SOURCE:\s*([^|\]]+?)\s*\|\s*PAGE\s*:\s*"
        r"(\d+(?:\s*,\s*\d+)*)\s*\]$",
        re.IGNORECASE
    )

    for block in citation_blocks:

        match = citation_pattern.fullmatch(block.strip())

        if not match:
            invalid_citations.append(
                ("MALFORMED CITATION", block)
            )
            continue

        filename, pages = match.groups()

        for page in pages.split(","):

            citation = (
                filename.strip(),
                int(page.strip())
            )

            if citation not in allowed_citations:
                invalid_citations.append(citation)
            else:
                valid_match_count += 1

    # Detect evidence markers that were not converted
    # into final source citations.
    leftover_evidence = re.findall(
        r"\[EVIDENCE:\s*[^\]]*\]",
        answer,
        re.IGNORECASE
    )

    for marker in leftover_evidence:
        invalid_citations.append(
            ("UNCONVERTED EVIDENCE MARKER", marker)
        )

    is_valid = (
        valid_match_count > 0
        and len(invalid_citations) == 0
    )

    return {
        "is_valid": is_valid,
        "invalid_citations": invalid_citations,
        "reason": (
            "All citation references match retrieved sources."
            if is_valid
            else "Missing or invalid citations detected."
        )
    }
