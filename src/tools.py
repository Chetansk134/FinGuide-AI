
from langchain_core.tools import tool

from src.financial_planner import compare_repayment_strategies
from src.retriever import search_documents
from src.hallucination_guard import check_relevance


@tool
def compare_debt_strategies(
    debts: list[dict],
    extra_payment: float = 0,
    goal: str = "save_interest"
):
    """
    Compare Snowball and Avalanche debt repayment strategies.

    Use this tool when users want to compare repayment methods
    or receive a debt repayment recommendation.

    Each debt must contain:
    name, balance, interest_rate, and minimum_payment.

    goal can be save_interest, quick_wins, or balanced.
    """

    try:
        result = compare_repayment_strategies(
            debts=debts,
            extra_payment=extra_payment,
            goal=goal
        )

        snowball = result["snowball"]
        avalanche = result["avalanche"]

        return (
            "DEBT REPAYMENT COMPARISON\n\n"

            f"User goal: {result['goal']}\n\n"

            "SNOWBALL STRATEGY:\n"
            f"Payoff duration: {snowball['months_to_payoff']} months\n"
            f"Total interest: {snowball['total_interest']}\n"
            f"Total repayment: {snowball['total_repayment']}\n\n"

            "AVALANCHE STRATEGY:\n"
            f"Payoff duration: {avalanche['months_to_payoff']} months\n"
            f"Total interest: {avalanche['total_interest']}\n"
            f"Total repayment: {avalanche['total_repayment']}\n\n"

            f"Interest difference (Snowball minus Avalanche): "
            f"{result['interest_saved']}\n"

            f"Payoff duration difference: "
            f"{result['months_difference']} months\n\n"

            f"Recommended strategy: "
            f"{result['recommended_strategy']}\n"

            f"Reason: {result['recommendation_reason']}"
        )

    except (ValueError, KeyError, TypeError) as error:
        return f"DEBT_COMPARISON_ERROR: {error}"

    except Exception:
        return (
            "DEBT_COMPARISON_ERROR: "
            "An unexpected error occurred while comparing debt strategies."
        )


@tool
def search_financial_documents(question: str):
    """
    Search the CFPB financial documents for information
    about debt, credit reports, and financial management.

    Use this tool for questions requiring information
    from the provided financial documents.
    """

    try:
        results = search_documents(question, k=6)

        if not results:
            return (
                "INSUFFICIENT_DOCUMENT_EVIDENCE: "
                "No relevant documents were retrieved."
            )

        # Check whether retrieved documents are relevant.
        guard_result = check_relevance(results)

        if not guard_result["is_relevant"]:
            return (
                "INSUFFICIENT_DOCUMENT_EVIDENCE: "
                "The provided financial documents do not contain "
                "sufficient relevant information to answer this question."
            )

        formatted_results = []

        for document, distance in results:

            source = document.metadata.get("source", "Unknown")
            page = document.metadata.get("page", "Unknown")

            formatted_results.append(
                f"Source: {source}\n"
                f"Page: {page}\n"
                f"Retrieval Distance: {distance}\n"
                f"Content: {document.page_content}"
            )

        return (
            "RETRIEVED FINANCIAL DOCUMENT EVIDENCE\n\n"
            + "\n\n".join(formatted_results)
        )

    except Exception:
        return (
            "DOCUMENT_SEARCH_ERROR: "
            "An unexpected error occurred while searching financial documents."
        )


if __name__ == "__main__":

    # Test 1: Financial document search

    question = "How can I manage my debt?"

    result = search_financial_documents.invoke({
        "question": question
    })

    print("\nFIN GUIDE AI - DOCUMENT SEARCH")
    print("=" * 60)
    print(result)

    # Test 2: Debt repayment comparison

    debts = [
        {
            "name": "Credit Card",
            "balance": 20000,
            "interest_rate": 18,
            "minimum_payment": 1000
        },
        {
            "name": "Personal Loan",
            "balance": 50000,
            "interest_rate": 12,
            "minimum_payment": 2000
        },
        {
            "name": "Car Loan",
            "balance": 30000,
            "interest_rate": 9,
            "minimum_payment": 1500
        }
    ]

    comparison = compare_debt_strategies.invoke({
        "debts": debts,
        "extra_payment": 2000,
        "goal": "save_interest"
    })

    print("\nDEBT STRATEGY COMPARISON")
    print("=" * 60)
    print(comparison)
