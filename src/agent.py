
import re
import sqlite3
import uuid

from langchain.agents import create_agent
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
    AIMessage,
)
from langgraph.checkpoint.sqlite import SqliteSaver

from src.rag import get_llm
from src.calculator import calculate_dti
from src.tools import (
    search_financial_documents,
    compare_debt_strategies,
)
from src.retriever import search_documents
from src.hallucination_guard import (
    check_relevance,
    validate_citations,
)


# --------------------------------------------------
# 1. REGISTER AGENT TOOLS
# --------------------------------------------------

tools = [
    calculate_dti,
    search_financial_documents,
    compare_debt_strategies,
]


# --------------------------------------------------
# 2. INITIALIZE GEMINI
# --------------------------------------------------

llm = get_llm()


# --------------------------------------------------
# 3. SQLITE CONVERSATION MEMORY
# --------------------------------------------------

conn = sqlite3.connect(
    "finguide_memory.db",
    check_same_thread=False,
)

checkpointer = SqliteSaver(conn)
checkpointer.setup()


# --------------------------------------------------
# 4. CREATE MAIN FINANCIAL AGENT
# --------------------------------------------------

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are FinGuide AI, an intelligent financial support assistant.

    Follow these rules:

    1. Use the calculate_dti tool only when the user asks you to
        calculate their Debt-to-Income ratio and provides the required
        numerical information.

        Whenever you calculate DTI:
        - Show the DTI formula.
        - Substitute the actual monthly debt payments and gross monthly income.
        - Show the calculation step by step.
        - Display the final DTI percentage clearly.

        Use this format:

        DTI = (Monthly Debt Payments / Gross Monthly Income) * 100

        Example:
        Monthly Debt Payments = 1500
        Gross Monthly Income = 5000

        DTI = (1500 / 5000) * 100
        DTI = 30%

        Final DTI Ratio: 30%
    2. Use compare_debt_strategies only when the user provides
       debt details and asks for a personalized repayment comparison.
    3. For questions about financial concepts, debt, credit reports,
       and topics covered by the provided PDFs, use only the CFPB
       document evidence supplied for the current question.
    4. Never answer a financial-document question from general
       knowledge, model knowledge, assumptions, or outside sources.
    5. Do not invent financial facts, strategies, statistics,
       recommendations, or external resources.
    6. If supplied CFPB evidence does not directly support an answer,
       clearly say that the documents do not contain sufficient
       information to answer reliably.
    7. Answer only the parts supported by the actual evidence.
    8. Include citations for factual information using this format:
       [SOURCE: filename.pdf | PAGE: 4]
    9. Only cite filenames and page numbers present in the evidence.
    10. Use simple, understandable language.
    11. You are a financial support assistant, not a financial advisor.
    """,
    checkpointer=checkpointer,
)


# --------------------------------------------------
# 5. CREATE A SEPARATE RAG ANSWER AGENT
# --------------------------------------------------

# This agent receives retrieved evidence directly.
# It has no tools, preventing additional searches or calculations
# from introducing information outside the current evidence.

rag_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are FinGuide AI, a financial-document question-answering assistant.

    Answer questions using only the CFPB evidence supplied in the
    current conversation message.

    Rules:
    1. Use only facts explicitly supported by the supplied evidence.
    2. Do not use general knowledge or outside information.
    3. Do not infer missing details or fill gaps.
    4. If the evidence does not answer a question, clearly say so.
    5. Every factual statement must include an evidence citation.
    6. Use only the Evidence IDs supplied in the current evidence.
    7. Use this exact citation format: [EVIDENCE: E1]
    8. Never invent an Evidence ID, filename, or page number.
    9. If multiple evidence chunks support a statement, cite them
       separately.
    10. Use simple, understandable language.
    """,
    checkpointer=checkpointer,
)


# --------------------------------------------------
# 6. EXTRACT TEXT FROM MODEL RESPONSES
# --------------------------------------------------

def extract_agent_text(content):

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, dict) and block.get("type") == "text":
                text_parts.append(block.get("text", ""))

            elif isinstance(block, str):
                text_parts.append(block)

        return "\n".join(text_parts).strip()

    return str(content)


# --------------------------------------------------
# 7. IDENTIFY DTI CALCULATION QUESTIONS
# --------------------------------------------------

def is_dti_request(question: str):

    question_lower = question.lower()

    has_dti_term = (
        "dti" in question_lower
        or "debt-to-income" in question_lower
        or "debt to income" in question_lower
    )

    calculation_intent = any(
        phrase in question_lower
        for phrase in (
            "calculate",
            "compute",
            "work out",
            "what is my",
            "find my",
            "tell me my",
        )
    )

    return has_dti_term and calculation_intent


def extract_numbers(text):

    return re.findall(
        r"-?\d+(?:,\d{3})*(?:\.\d+)?",
        text,
    )


def get_dti_clarification(question: str):

    question_lower = question.lower()
    numeric_values = extract_numbers(question)

    if len(numeric_values) >= 2:
        return None

    has_income_label = bool(
        re.search(
            r"(?:monthly|gross)\s+income|income\s*(?:is|of|:|=)",
            question_lower,
        )
    )

    has_debt_label = any(
        phrase in question_lower
        for phrase in (
            "monthly debt payments",
            "monthly debt payment",
            "debt payments",
            "debt payment",
        )
    )

    if has_income_label and not has_debt_label:
        return (
            "I have your monthly income. What are your monthly debt "
            "payments? I need that amount to calculate your DTI ratio."
        )

    if has_debt_label and not has_income_label:
        return (
            "I have your monthly debt payments. What is your gross "
            "monthly income? I need that amount to calculate your DTI ratio."
        )

    return (
        "Please provide both your gross monthly income and your total "
        "monthly debt payments so I can calculate your DTI ratio."
    )


# --------------------------------------------------
# 8. IDENTIFY PENDING DTI CLARIFICATIONS
# --------------------------------------------------

def get_pending_dti_details(messages):

    if len(messages) < 2:
        return None

    last_assistant = None
    original_question = None

    for message in reversed(messages):

        if isinstance(message, AIMessage) and last_assistant is None:

            assistant_text = extract_agent_text(message.content)

            if assistant_text:
                last_assistant = assistant_text.lower()

        elif isinstance(message, HumanMessage) and last_assistant:

            candidate = extract_agent_text(message.content)

            if is_dti_request(candidate):
                original_question = candidate
                break

    if not last_assistant or not original_question:
        return None

    original_numbers = extract_numbers(original_question)

    if "what are your monthly debt payments" in last_assistant:

        if not original_numbers:
            return None

        return {
            "missing_field": "debt",
            "known_amount": original_numbers[-1],
        }

    if "what is your gross monthly income" in last_assistant:

        if not original_numbers:
            return None

        return {
            "missing_field": "income",
            "known_amount": original_numbers[-1],
        }

    if (
        "please provide both your gross monthly income" in last_assistant
    ):
        return {
            "missing_field": "both",
            "known_amount": None,
        }

    return None


# --------------------------------------------------
# 9. IDENTIFY DEBT PLANNING REQUESTS
# --------------------------------------------------

def is_debt_planning_request(question: str):

    question_lower = question.lower()

    comparison_keywords = [
        "compare",
        "comparison",
        "which strategy",
        "which method",
        "snowball vs",
        "avalanche vs",
        "snowball and avalanche",
        "compare snowball",
        "compare avalanche",
    ]

    has_comparison_intent = any(
        keyword in question_lower
        for keyword in comparison_keywords
    )

    numeric_values = extract_numbers(question)

    return (
        has_comparison_intent
        and len(numeric_values) >= 3
    )


# --------------------------------------------------
# 10. EXTRACT SOURCES FROM RETRIEVED DOCUMENTS
# --------------------------------------------------

def extract_sources_from_documents(results):

    sources = []

    for item in results:

        if hasattr(item, "metadata"):
            document = item

        elif (
            isinstance(item, tuple)
            and item
            and hasattr(item[0], "metadata")
        ):
            document = item[0]

        else:
            continue

        metadata = document.metadata or {}

        filename = metadata.get("source")
        page = metadata.get("page")

        if filename is None or page is None:
            continue

        try:
            page = int(page)
        except (TypeError, ValueError):
            continue

        source_info = {
            "source": (
                str(filename)
                .replace("\\", "/")
                .split("/")[-1]
            ),
            "page": page,
        }

        if source_info not in sources:
            sources.append(source_info)

    return sources


# --------------------------------------------------
# 11. FORMAT RETRIEVED CFPB EVIDENCE
# --------------------------------------------------

def format_retrieved_context(results):

    evidence_blocks = []

    for index, item in enumerate(results, start=1):

        if (
            isinstance(item, tuple)
            and item
            and hasattr(item[0], "page_content")
        ):
            document = item[0]
            distance = item[1] if len(item) > 1 else None

        elif hasattr(item, "page_content"):
            document = item
            distance = None

        else:
            continue

        metadata = document.metadata or {}

        filename = metadata.get("source", "Unknown source")
        page = metadata.get("page", "Unknown page")

        filename = (
            str(filename)
            .replace("\\", "/")
            .split("/")[-1]
        )

        block = (
            f"Evidence ID: E{index}\n"
            f"Source: {filename}\n"
            f"Page: {page}\n"
        )

        if distance is not None:
            block += f"Retrieval distance: {distance}\n"

        block += f"Content:\n{document.page_content}"

        evidence_blocks.append(block)

    return "\n\n---\n\n".join(evidence_blocks)


# --------------------------------------------------
# 12. CREATE EVIDENCE ID MAP
# --------------------------------------------------

def extract_evidence_map(results):

    evidence_map = {}

    for index, item in enumerate(results, start=1):

        if (
            isinstance(item, tuple)
            and item
            and hasattr(item[0], "page_content")
        ):
            document = item[0]

        elif hasattr(item, "page_content"):
            document = item

        else:
            continue

        metadata = document.metadata or {}

        filename = metadata.get("source")
        page = metadata.get("page")

        if filename is None or page is None:
            continue

        try:
            page = int(page)
        except (TypeError, ValueError):
            continue

        filename = (
            str(filename)
            .replace("\\", "/")
            .split("/")[-1]
        )

        evidence_map[f"E{index}"] = {
            "source": filename,
            "page": page,
        }

    return evidence_map


# --------------------------------------------------
# 13. CONVERT EVIDENCE CITATIONS
# --------------------------------------------------

def convert_evidence_citations(answer, evidence_map):

    invalid_ids = []

    pattern = re.compile(
        r"\[EVIDENCE:\s*((?:E\d+)"
        r"(?:\s*,\s*(?:EVIDENCE:\s*)?E\d+)*)\]",
        re.IGNORECASE,
    )

    def replace_citation(match):

        evidence_ids = re.findall(
            r"E\d+",
            match.group(1),
            re.IGNORECASE,
        )

        citations = []
        seen_citations = set()
        local_invalid_ids = []

        for evidence_id in evidence_ids:

            evidence_id = evidence_id.upper()

            if evidence_id not in evidence_map:
                local_invalid_ids.append(evidence_id)
                continue

            source_info = evidence_map[evidence_id]

            citation_key = (
                source_info["source"],
                source_info["page"],
            )

            if citation_key not in seen_citations:

                seen_citations.add(citation_key)

                citations.append(
                    f"[SOURCE: {source_info['source']} | "
                    f"PAGE: {source_info['page']}]"
                )

        if local_invalid_ids:
            invalid_ids.extend(local_invalid_ids)
            return match.group(0)

        return " ".join(citations)

    converted_answer = pattern.sub(
        replace_citation,
        answer,
    )

    return converted_answer, invalid_ids


# --------------------------------------------------
# 14. REWRITE FOLLOW-UP QUESTIONS
# --------------------------------------------------

def rewrite_follow_up_question(question, messages):

    conversation_history = []

    for message in messages[-8:]:

        if isinstance(message, HumanMessage):

            conversation_history.append(
                f"User: {extract_agent_text(message.content)}"
            )

        elif isinstance(message, AIMessage):

            assistant_text = extract_agent_text(message.content)

            if assistant_text:
                conversation_history.append(
                    f"Assistant: {assistant_text}"
                )

    history = "\n".join(conversation_history)

    prompt = f"""
    You are a query rewriting assistant.

    Convert the latest user question into a standalone search query
    using the conversation history.

    Rules:
    1. Resolve references such as "it", "that strategy",
       "the previous method", and "the above".
    2. Preserve the original meaning.
    3. Do not answer the question.
    4. Return only the rewritten search query.

    Conversation history:
    {history}

    Latest question:
    {question}
    """

    response = llm.invoke(prompt)

    rewritten_question = extract_agent_text(
        response.content
    ).strip()

    return rewritten_question or question


# --------------------------------------------------
# 15. MAIN FIN GUIDE FUNCTION
# --------------------------------------------------

def ask_fin_guide(question: str, thread_id: str = "user_1"):

    if not question or not question.strip():
        return "Please enter a question."

    question = question.strip()

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    # STEP 1: LOAD CONVERSATION HISTORY

    state = agent.get_state(config)

    previous_messages = (
        state.values.get("messages", [])
        if state.values
        else []
    )

    # STEP 2: CHECK FOR A PENDING DTI CLARIFICATION

    pending_dti = get_pending_dti_details(previous_messages)

    if pending_dti:

        follow_up_numbers = extract_numbers(question)

        if pending_dti["missing_field"] == "both":

            if len(follow_up_numbers) < 2:
                return (
                    "Please provide both your gross monthly income "
                    "and your total monthly debt payments as numbers."
                )

            income_amount = follow_up_numbers[-2]
            debt_amount = follow_up_numbers[-1]

            question = (
                f"My gross monthly income is {income_amount} and "
                f"my monthly debt payments are {debt_amount}. "
                "Calculate my debt-to-income ratio."
            )

        else:

            if not follow_up_numbers:
                if pending_dti["missing_field"] == "debt":
                    return (
                        "Please provide your monthly debt payment "
                        "amount as a number."
                    )

                return (
                    "Please provide your gross monthly income "
                    "as a number."
                )

            supplied_amount = follow_up_numbers[-1]

            if pending_dti["missing_field"] == "debt":

                question = (
                    f"My monthly income is "
                    f"{pending_dti['known_amount']} and "
                    f"my monthly debt payments are {supplied_amount}. "
                    "Calculate my debt-to-income ratio."
                )

            else:

                question = (
                    f"My monthly debt payments are "
                    f"{pending_dti['known_amount']} and "
                    f"my gross monthly income is {supplied_amount}. "
                    "Calculate my debt-to-income ratio."
                )

    # STEP 3: HANDLE DTI CALCULATIONS

    if is_dti_request(question):

        clarification = get_dti_clarification(question)

        if clarification:

            agent.update_state(
                config,
                {
                    "messages": [
                        HumanMessage(content=question),
                        AIMessage(content=clarification),
                    ]
                },
            )

            return clarification

        response = agent.invoke(
            {
                "messages": [
                    HumanMessage(content=question)
                ]
            },
            config=config,
        )

        final_message = response["messages"][-1]

        return extract_agent_text(final_message.content)

    # STEP 4: HANDLE PERSONALIZED DEBT COMPARISONS

    if is_debt_planning_request(question):

        response = agent.invoke(
            {
                "messages": [
                    HumanMessage(content=question)
                ]
            },
            config=config,
        )

        final_message = response["messages"][-1]

        return extract_agent_text(final_message.content)

    # STEP 5: REWRITE FOLLOW-UP QUESTIONS

    if previous_messages:

        search_question = rewrite_follow_up_question(
            question,
            previous_messages,
        )

    else:
        search_question = question

    print("\nORIGINAL QUESTION:", question)
    print("\nSEARCH QUESTION:", search_question)

    # STEP 6: RETRIEVE CFPB DOCUMENTS

    results = search_documents(
        search_question,
        k=10,
    )

    # STEP 7: CHECK DOCUMENT RELEVANCE

    guard_result = check_relevance(results)

    print("\nRELEVANCE CHECK:", guard_result)

    if not guard_result["is_relevant"]:

        return (
            "I could not find sufficient relevant information "
            "in the provided financial documents to answer "
            "your question reliably."
        )

    # STEP 8: EXTRACT RETRIEVED EVIDENCE

    sources = extract_sources_from_documents(results)

    retrieved_context = format_retrieved_context(results)

    evidence_map = extract_evidence_map(results)

    print("\nDEBUG - EVIDENCE MAP:")
    print(evidence_map)

    print("\nDEBUG - FULL RETRIEVED CONTEXT:")
    print(retrieved_context)

    print("\nDEBUG - EXTRACTED SOURCES:")
    print(sources)

    if not sources or not retrieved_context.strip():

        return (
            "I could not find sufficient usable evidence in the "
            "provided financial documents to answer your question "
            "reliably."
        )

    # STEP 9: PREPARE EVIDENCE INSTRUCTIONS

    evidence_instructions = f"""
    EVIDENCE FOR THE CURRENT USER QUESTION

    The following text is retrieved from the user's provided CFPB
    documents. It is the only permitted source for answering this
    financial-information question.

    STRICT GROUNDING RULES:

    1. Use only facts explicitly supported by the retrieved evidence.
    2. Do not use general knowledge or outside information.
    3. Do not infer missing details or fill gaps.
    4. If the evidence does not answer part of the question, clearly
       state that the provided documents do not contain sufficient
       information for that part.
    5. Every factual statement must include an evidence citation.
    6. Cite using only the Evidence IDs provided below.
    7. Use this exact format: [EVIDENCE: E1]
    8. Never generate source filenames or page numbers yourself.
    9. Never invent an Evidence ID.
    10. Each citation must contain exactly one Evidence ID.
    11. If multiple evidence chunks support a statement, cite them
        separately.
    12. If the retrieved evidence does not support a detail,
        do not include it.

    RETRIEVED CFPB DOCUMENT CONTENT:

    {retrieved_context}
    """

    # STEP 10: GENERATE ANSWER USING THE TOOL-FREE RAG AGENT

    rag_config = {
        "configurable": {
            "thread_id": (
                f"{thread_id}_rag_{uuid.uuid4().hex}"
            )
        }
    }

    response = rag_agent.invoke(
        {
            "messages": [
                SystemMessage(content=evidence_instructions),
                HumanMessage(content=question),
            ]
        },
        config=rag_config,
    )

    for message in response["messages"]:

        if isinstance(message, ToolMessage):
            print("\nTOOL EXECUTED:", message.name)
            print("TOOL RESULT:", message.content)

    # STEP 11: EXTRACT THE FINAL ANSWER

    final_message = response["messages"][-1]

    answer = extract_agent_text(final_message.content)

    answer, invalid_evidence_ids = convert_evidence_citations(
        answer,
        evidence_map,
    )

    print("\nDEBUG - CONVERTED ANSWER:")
    print(answer)

    print("\nDEBUG - INVALID EVIDENCE IDS:")
    print(invalid_evidence_ids)

    # STEP 12: VALIDATE CITATIONS

    if invalid_evidence_ids:
        return (
            "I generated a response with invalid evidence references."
        )

    # Do not return an answer containing unconverted evidence markers.

    if re.search(r"\[EVIDENCE:", answer, re.IGNORECASE):
        return (
            "I generated a response with incomplete evidence citations."
        )

    citation_result = validate_citations(answer, sources)

    print("\nDEBUG - GENERATED ANSWER:")
    print(answer)

    print("\nDEBUG - EXTRACTED SOURCES:")
    print(sources)

    print("\nDEBUG - CITATION VALIDATION:")
    print(citation_result)

    if not citation_result["is_valid"]:

        return (
            "I generated a response, but could not verify its "
            "document citations. Please try asking the question again."
        )

    # STEP 13: SAVE RAG QUESTION AND ANSWER IN MAIN CONVERSATION MEMORY

    # The RAG agent uses an isolated thread for each question so that
    # old evidence is not accidentally reused.
    # We save only the user's question and final answer in the main
    # conversation history for future follow-up question rewriting.

    agent.update_state(
        config,
        {
            "messages": [
                HumanMessage(content=question),
                AIMessage(content=answer),
            ]
        },
    )

    return answer


# --------------------------------------------------
# 16. TEST THE AGENT
# --------------------------------------------------

if __name__ == "__main__":

    conversation_id = "finguide_integration_test"

    questions = [

        # Test 1: Out-of-domain question
        "What is the capital of Japan?",

        # Test 2: Financial document search
        "How can I manage my debt?",

        # Test 3: DTI calculator
        (
            "My monthly income is 5000 and my monthly debt payments "
            "are 1500. Calculate my DTI."
        ),

        # Test 4: Debt repayment comparison
        """I have three debts:

        Credit Card: balance 20000, interest rate 18%,
        minimum payment 1000.

        Personal Loan: balance 50000, interest rate 12%,
        minimum payment 2000.

        Car Loan: balance 30000, interest rate 9%,
        minimum payment 1500.

        I can pay an additional 2000 every month.

        Compare Snowball and Avalanche strategies.
        My goal is to save maximum interest."""
    ]

    for question in questions:

        print("\n" + "=" * 70)
        print("USER:", question)

        answer = ask_fin_guide(
            question,
            thread_id=conversation_id,
        )

        print("\nFIN GUIDE AI:")
        print(answer)
