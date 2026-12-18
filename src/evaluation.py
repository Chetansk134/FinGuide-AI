
"""Evaluation pipeline for FinGuide-AI."""

import csv
import re
from pathlib import Path

from src.retriever import search_documents
from src.hallucination_guard import check_relevance
from src.rag import get_llm, extract_response_text, generate_answer


# Resolve all report paths relative to the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVALUATION_DIR = PROJECT_ROOT / "evaluation_results"


EVALUATION_DATASET = [
    {"question": "How can I manage my debt?", "expected_relevant": True},
    {"question": "What is a credit report?", "expected_relevant": True},
    {
        "question": "How can I dispute incorrect information on my credit report?",
        "expected_relevant": True,
    },
    {"question": "What is the capital of Japan?", "expected_relevant": False},
    {"question": "How do I cook biryani?", "expected_relevant": False},
    {"question": "What factors affect my credit score?", "expected_relevant": True},
    {"question": "How can I create a monthly budget?", "expected_relevant": True},
    {"question": "What should I do if I cannot pay my bills?", "expected_relevant": True},
    {"question": "How can I improve my credit history?", "expected_relevant": True},
    {
        "question": "What is the difference between a credit report and a credit score?",
        "expected_relevant": True,
    },
    {"question": "How do I apply for a passport?", "expected_relevant": False},
    {"question": "Who won the latest cricket World Cup?", "expected_relevant": False},
    {"question": "Explain Python decorators.", "expected_relevant": False},
    {"question": "What is the weather in Bengaluru?", "expected_relevant": False},
    {"question": "How do I build a React application?", "expected_relevant": False},
]


FINANCIAL_TEST_QUESTIONS = [
    "How can I manage my debt?",
    "What is a credit report?",
    "How can I dispute incorrect information on my credit report?",
]


def generate_shared_answers():
    """
    Generate each financial answer once.

    The same answer and retrieved context are reused
    for citation and groundedness evaluation.
    """

    answers = {}

    for question in FINANCIAL_TEST_QUESTIONS:

        try:
            result = generate_answer(question)

            if not isinstance(result, dict):
                raise ValueError(
                    "generate_answer returned an unexpected result."
                )

            if not isinstance(result.get("answer"), str):
                raise ValueError(
                    "Generated answer is missing or invalid."
                )

            answers[question] = {
                "result": result,
                "error": None,
            }

        except Exception as exc:
            answers[question] = {
                "result": None,
                "error": str(exc),
            }

            print(
                f"\nAnswer generation failed for: {question}"
            )
            print(f"Error: {exc}")

    return answers


def evaluate_retrieval():
    """Evaluate relevant and irrelevant document retrieval."""

    results = []

    true_positive = 0
    true_negative = 0
    false_positive = 0
    false_negative = 0

    print("\n========== RETRIEVAL EVALUATION ==========")

    for test_case in EVALUATION_DATASET:

        question = test_case["question"]
        expected = test_case["expected_relevant"]

        try:
            documents = search_documents(question, k=6)
            relevance = check_relevance(documents)

            actual = relevance["is_relevant"]

            if not isinstance(actual, bool):
                raise ValueError(
                    "Relevance result must contain a boolean is_relevant."
                )

            best_distance = relevance.get("best_distance")
            passed = actual == expected

        except Exception as exc:

            actual = None
            best_distance = None
            passed = False

            print(f"\nEvaluation error for: {question}")
            print(f"Error: {exc}")

        if actual is not None:

            if expected and actual:
                true_positive += 1

            elif not expected and not actual:
                true_negative += 1

            elif not expected and actual:
                false_positive += 1

            elif expected and not actual:
                false_negative += 1

        results.append({
            "question": question,
            "expected": expected,
            "actual": actual,
            "passed": passed,
            "best_distance": best_distance,
        })

        status = "PASS" if passed else "FAIL"

        print(f"\n[{status}] {question}")
        print(f"Expected relevant: {expected}")
        print(f"Actual relevant: {actual}")
        print(f"Best distance: {best_distance}")

    total = len(results)
    passed_count = sum(item["passed"] for item in results)

    accuracy = (
        passed_count / total * 100
        if total else 0
    )

    precision_denominator = true_positive + false_positive
    recall_denominator = true_positive + false_negative

    precision = (
        true_positive / precision_denominator
        if precision_denominator else 0
    )

    recall = (
        true_positive / recall_denominator
        if recall_denominator else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n========== RETRIEVAL SUMMARY ==========")
    print(f"Total questions: {total}")
    print(f"Passed: {passed_count}")
    print(f"Failed: {total - passed_count}")
    print(f"Accuracy: {accuracy:.2f}%")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 score: {f1_score:.4f}")

    print("\nConfusion matrix:")
    print(f"True positives: {true_positive}")
    print(f"True negatives: {true_negative}")
    print(f"False positives: {false_positive}")
    print(f"False negatives: {false_negative}")

    return results


def evaluate_citations(generated_answers=None):
    """
    Evaluate citation validity.

    Accepts previously generated answers to avoid
    generating a different answer for the same question.
    """

    if generated_answers is None:
        generated_answers = generate_shared_answers()

    results = []

    print("\n========== CITATION EVALUATION ==========")

    for question in FINANCIAL_TEST_QUESTIONS:

        print(f"\nQuestion: {question}")

        answer_data = generated_answers.get(question)

        if not answer_data or answer_data["error"]:

            error = (
                answer_data["error"]
                if answer_data
                else "Answer generation was not available."
            )

            results.append({
                "question": question,
                "status": "FAIL",
                "reason": f"Answer generation failed: {error}",
            })

            print("Result: FAIL")
            continue

        result = answer_data["result"]
        validation = result.get("citation_check")

        if not isinstance(validation, dict):

            passed = False
            reason = "Citation validation result is missing or invalid."

        else:

            passed = validation.get("is_valid") is True

            reason = validation.get(
                "reason",
                "No validation reason provided.",
            )

        if not passed:

            print("\n========== CITATION DEBUG ==========")
            print("\nGENERATED ANSWER:")
            print(result["answer"])

            print("\nRETRIEVED SOURCES:")
            for source in result.get("sources", []):
                print(source)

            print("\nVALIDATION RESULT:")
            print(validation)

        status = "PASS" if passed else "FAIL"

        print("Citation validation:", passed)
        print("Reason:", reason)
        print("Result:", status)

        results.append({
            "question": question,
            "status": status,
            "reason": str(reason),
        })

    return results


def extract_section(text, section_name, next_section=None):
    """Extract a named section from the evaluation response."""

    if next_section:

        pattern = (
            rf"^\s*{re.escape(section_name)}\s*:\s*"
            rf"(.*?)"
            rf"(?=^\s*{re.escape(next_section)}\s*:|\Z)"
        )

    else:

        pattern = (
            rf"^\s*{re.escape(section_name)}\s*:\s*(.*)"
        )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )

    if not match:
        return ""

    return match.group(1).strip()


def parse_groundedness_evaluation(evaluation):
    """
    Parse groundedness evaluation.

    Missing or malformed sections remain detectable
    and cannot accidentally produce a PASS.
    """

    if not isinstance(evaluation, str):
        evaluation = ""

    grounded_match = re.search(
        r"^\s*GROUNDED\s*:\s*(YES|NO)\s*$",
        evaluation,
        re.IGNORECASE | re.MULTILINE,
    )

    grounded = (
        grounded_match.group(1).upper()
        if grounded_match
        else "UNKNOWN"
    )

    supported_text = extract_section(
        evaluation,
        "SUPPORTED CLAIMS",
        "UNSUPPORTED CLAIMS",
    )

    unsupported_text = extract_section(
        evaluation,
        "UNSUPPORTED CLAIMS",
        "REASON",
    )

    reason = extract_section(
        evaluation,
        "REASON",
    )

    def get_claims(section_text):

        claims = []

        for line in section_text.splitlines():

            line = line.strip()

            # Accept bullets and numbered claims.
            line = re.sub(
                r"^(?:[-*•]|\d+[.)])\s*",
                "",
                line,
            ).strip()

            if not line:
                continue

            if line.casefold() in {
                "none",
                "none.",
                "n/a",
                "no unsupported claims",
                "no unsupported claims.",
            }:
                continue

            claims.append(line)

        return claims

    supported_claims = get_claims(supported_text)
    unsupported_claims = get_claims(unsupported_text)

    return {
        "grounded": grounded,
        "supported_claims": supported_claims,
        "unsupported_claims": unsupported_claims,
        "reason": reason,
        "format_valid": bool(
            grounded_match
            and supported_text
            and unsupported_text
            and reason
        ),
    }


def evaluate_groundedness(generated_answers=None):
    """
    Evaluate whether generated answers are supported
    by their retrieved financial document context.
    """

    if generated_answers is None:
        generated_answers = generate_shared_answers()

    llm = get_llm()
    results = []

    print("\n========== GROUNDEDNESS EVALUATION ==========")

    for question in FINANCIAL_TEST_QUESTIONS:

        print(f"\nQuestion: {question}")

        answer_data = generated_answers.get(question)

        if not answer_data or answer_data["error"]:

            error = (
                answer_data["error"]
                if answer_data
                else "Answer generation was not available."
            )

            results.append({
                "question": question,
                "grounded": "NOT EVALUATED",
                "supported_count": 0,
                "unsupported_count": 0,
                "status": "FAIL",
                "reason": f"Answer generation failed: {error}",
            })

            print("Groundedness: NOT EVALUATED")
            print("Status: FAIL")
            continue

        result = answer_data["result"]

        answer = result["answer"]
        context = result.get("context")

        if not context:

            results.append({
                "question": question,
                "grounded": "NOT EVALUATED",
                "supported_count": 0,
                "unsupported_count": 0,
                "status": "FAIL",
                "reason": "No relevant context was retrieved.",
            })

            print("Groundedness: NOT EVALUATED")
            print("Reason: No relevant context was retrieved.")
            print("Status: FAIL")
            continue

        evaluation_prompt = f"""
You are a strict factual groundedness evaluator.

Determine whether every factual claim in the answer
is supported by the provided financial document context.

DOCUMENT CONTEXT:
{context}

GENERATED ANSWER:
{answer}

Evaluation rules:

1. Check every financial or document-related factual claim.
2. A claim is supported only if the context provides sufficient evidence.
3. Do not use outside knowledge.
4. Do not assume missing information.
5. Identify unsupported or contradictory financial claims.
6. Ignore greetings and general conversational wording.
7. Ignore assistant identity statements such as "I am FinGuide AI".
8. Ignore standard safety disclaimers.
9. Do not classify identity statements or disclaimers as unsupported claims.
10. Evaluate only claims that require factual evidence from the documents.
11. List every supported and unsupported factual claim separately.
12. If there are no unsupported claims, write NONE.
13. If there are no supported claims, write NONE.
14. If the answer contains no factual claims requiring document evidence,
    explain this in the REASON section.

Return your evaluation in this exact format:

GROUNDED: YES or NO

SUPPORTED CLAIMS:
- Claim 1

UNSUPPORTED CLAIMS:
- Claim 1

REASON:
Brief explanation.
"""

        try:

            response = llm.invoke(evaluation_prompt)
            evaluation = extract_response_text(response)

            parsed = parse_groundedness_evaluation(evaluation)

            grounded = parsed["grounded"]

            supported_count = len(
                parsed["supported_claims"]
            )

            unsupported_count = len(
                parsed["unsupported_claims"]
            )

            format_valid = parsed["format_valid"]

            # Missing or malformed output must not pass.
            status = (
                "PASS"
                if (
                    format_valid
                    and grounded == "YES"
                    and unsupported_count == 0
                )
                else "FAIL"
            )

            reason = parsed["reason"]

        except Exception as exc:

            grounded = "UNKNOWN"
            supported_count = 0
            unsupported_count = 0
            status = "FAIL"
            reason = f"Groundedness evaluation failed: {exc}"

        print("\nGrounded:", grounded)
        print("Supported claims:", supported_count)
        print("Unsupported claims:", unsupported_count)
        print("Status:", status)
        print("Reason:", reason)

        results.append({
            "question": question,
            "grounded": grounded,
            "supported_count": supported_count,
            "unsupported_count": unsupported_count,
            "status": status,
            "reason": reason,
        })

    evaluated_results = [
        item
        for item in results
        if item["status"] in {"PASS", "FAIL"}
    ]

    total = len(evaluated_results)

    passed = sum(
        item["status"] == "PASS"
        for item in evaluated_results
    )

    failed = total - passed

    groundedness_percentage = (
        passed / total * 100
        if total
        else 0
    )

    print("\n========== GROUNDEDNESS SUMMARY ==========")
    print("Total evaluated:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print(f"Groundedness percentage: {groundedness_percentage:.2f}%")

    EVALUATION_DIR.mkdir(parents=True, exist_ok=True)

    csv_path = EVALUATION_DIR / "groundedness_evaluation.csv"

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "question",
                "grounded",
                "supported_count",
                "unsupported_count",
                "status",
                "reason",
            ],
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nEvaluation report saved to: {csv_path}")

    return results


def generate_consolidated_report():
    """Run all evaluations and generate one consolidated CSV."""

    # Generate each answer only once.
    generated_answers = generate_shared_answers()

    retrieval_results = evaluate_retrieval()

    citation_results = evaluate_citations(
        generated_answers
    )

    groundedness_results = evaluate_groundedness(
        generated_answers
    )

    EVALUATION_DIR.mkdir(parents=True, exist_ok=True)

    report_path = (
        EVALUATION_DIR
        / "consolidated_evaluation_report.csv"
    )

    report = []

    # Retrieval results.
    for item in retrieval_results:

        expected_label = (
            "Relevant" if item["expected"] else "Irrelevant"
        )

        actual_label = (
            "Relevant"
            if item["actual"] is True
            else "Irrelevant"
            if item["actual"] is False
            else "Not evaluated"
        )

        report.append({
            "evaluation_type": "Retrieval",
            "question": item["question"],
            "expected_relevance": expected_label,
            "actual_relevance": actual_label,
            "best_distance": (
                round(item["best_distance"], 4)
                if item["best_distance"] is not None
                else ""
            ),
            "status": "PASS" if item["passed"] else "FAIL",
            "details": (
                f"Expected: {expected_label}; "
                f"Actual: {actual_label}; "
                f"Best distance: {item['best_distance']}"
            ),
        })

    # Citation results.
    for item in citation_results:

        report.append({
            "evaluation_type": "Citation",
            "question": item["question"],
            "expected_relevance": "",
            "actual_relevance": "",
            "best_distance": "",
            "status": item["status"],
            "details": item["reason"],
        })

    # Groundedness results.
    for item in groundedness_results:

        report.append({
            "evaluation_type": "Groundedness",
            "question": item["question"],
            "expected_relevance": "",
            "actual_relevance": "",
            "best_distance": "",
            "status": item["status"],
            "details": (
                f"Supported: {item['supported_count']}, "
                f"Unsupported: {item['unsupported_count']}. "
                f"{item['reason']}"
            ),
        })

    with open(
        report_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "evaluation_type",
                "question",
                "expected_relevance",
                "actual_relevance",
                "best_distance",
                "status",
                "details",
            ],
        )

        writer.writeheader()
        writer.writerows(report)

    total = len(report)

    passed = sum(
        item["status"] == "PASS"
        for item in report
    )

    failed = total - passed

    print("\n========== CONSOLIDATED REPORT ==========")
    print("Total test cases:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print(
        f"Overall pass rate: "
        f"{(passed / total * 100) if total else 0:.2f}%"
    )

    print(f"\nReport saved to: {report_path}")

    return report


if __name__ == "__main__":
    generate_consolidated_report()
