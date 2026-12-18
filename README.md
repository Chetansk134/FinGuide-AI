# FinGuide AI

**An AI-powered financial support assistant for debt management, credit
reports, debt-to-income (DTI) calculations, and debt repayment
planning.**

FinGuide AI is a modular monolithic Python application. It combines a
Streamlit interface, a tool-using AI agent, retrieval-augmented
generation (RAG), deterministic financial calculations, debt repayment
simulations, local persistence, and evaluation utilities.

> **Disclaimer:** FinGuide AI is an educational support tool, not a
> financial advisor. Calculations and repayment simulations are
> estimates based on the information entered by the user.

## Features

-   **Financial Assistant:** Answers questions about debt, credit
    reports, and topics covered by the CFPB knowledge base. Uses
    retrieved passages and source/page citations.
-   **DTI Calculator:** Calculates debt-to-income ratio from gross
    monthly income and monthly debt payments.
-   **Financial Insights:** Compares Snowball and Avalanche repayment
    strategies, displays interest and payoff estimates, charts monthly
    balances, tracks progress, and exports a CSV schedule.
-   **Financial Health Dashboard:** Summarizes user-entered income,
    expenses, obligations, and cash flow.
-   **Personalized Action Plan:** Presents planning indicators and
    supports goal/progress tracking.
-   **Evaluation Dashboard:** Displays retrieval and groundedness
    evaluation reports.

## Architecture at a glance

![FinGuide AI System Architecture](screenshots/FinGuide%20AI%20System%20Architecture.png)

### LangChain vs LangGraph

The application creates its agent with **LangChain's `create_agent`
API** (`langchain.agents.create_agent`). That agent runs on the
LangGraph runtime. The project also uses **LangGraph's SQLite
checkpointer** (`SqliteSaver`) to persist conversation state.

-   Agent API used: LangChain `create_agent`.
-   Underlying agent execution runtime: LangGraph.
-   Conversation checkpointing: LangGraph SQLite checkpointer.
-   The project does **not** implement a custom hand-written
    `StateGraph` workflow.

## Request flows

### Document-grounded assistant question

1.  The user submits a question through the Streamlit assistant page.
2.  `ui_pages/assistant.py` calls the assistant entry point in
    `src/agent.py`.
3.  The agent determines whether the request needs document retrieval or
    a supported tool.
4.  For a document question, `src/retriever.py` searches the ChromaDB
    collection using the configured embedding model.
5.  Relevant chunks and their source/page metadata are returned.
6.  `src/hallucination_guard.py` checks retrieval relevance and
    validates citations.
7.  Google Gemini generates a plain-language response using the supplied
    CFPB evidence and the agent instructions.
8.  The response is returned to Streamlit.

The agent instructions require financial-document answers to use the
supplied CFPB evidence, avoid unsupported claims, cite source and page
information, and say when the documents do not contain enough
information.

### DTI calculation

The application validates gross monthly income and monthly debt
payments, then `src/calculator.py` calculates:

\[ `\text{DTI (\%)}`{=tex} =
`\frac{\text{Monthly debt payments}}{\text{Gross monthly income}}`{=tex}
`\times 100`{=tex} \]

The same calculation is available as an agent tool for requests that
include the required numerical information.

### Debt repayment comparison

The user enters debt balances, interest rates, and repayment
information. `src/debt_simulator.py` simulates monthly interest,
payments, and remaining balances. `src/financial_planner.py` compares:

-   **Snowball:** prioritizes the smallest outstanding balance.
-   **Avalanche:** prioritizes the highest interest rate.

The UI compares total interest, total repayment, estimated payoff
duration, potential interest savings, monthly balances, individual
payoff milestones, and progress. It also exports a repayment schedule as
CSV.

## Technology stack

  Area                          Technology
  ----------------------------- -------------------------------------
  Language                      Python 3.13.x (tested with 3.13.12)
  UI                            Streamlit
  LLM                           Google Gemini
  Agent API                     LangChain `create_agent`
  Agent runtime/checkpointing   LangGraph
  Embeddings                    Hugging Face Sentence Transformers
  Vector database               ChromaDB
  PDF extraction                pypdf
  Data processing               pandas, NumPy
  Charts                        Plotly
  Persistence                   SQLite
  Testing                       pytest

## Project structure

``` text
FinGuide-AI/
├── app.py                         # Streamlit entry point and page routing
├── common.py                      # Shared constants, state, and helpers
├── layout.py                      # Sidebar and hero layout
├── styles.py                      # Global styling
├── requirements.txt               # Python dependencies
├── .env                           # Local API credentials; never commit
├── .gitignore
│
├── data/
│   ├── bcfp_your-money-goals_debt_booklet_print.pdf
│   ├── cfpb_ymyg_want-credit-to-work-for-you_booklet_print.pdf
│   └── goal_progress.db            # Local goal/progress database
│
├── src/
│   ├── agent.py                    # Agent setup, routing, and response handling
│   ├── calculator.py               # DTI calculation
│   ├── config.py                   # Model, paths, and application configuration
│   ├── debt_simulator.py           # Monthly debt repayment simulation
│   ├── document_processor.py        # PDF extraction and chunking
│   ├── embeddings.py                # Embedding model initialization
│   ├── evaluation.py               # Retrieval and groundedness evaluation
│   ├── financial_planner.py        # Snowball/Avalanche comparison
│   ├── goal_tracker.py             # Goal/progress persistence
│   ├── hallucination_guard.py      # Relevance and citation checks
│   ├── personalized_planner.py     # Personalized financial calculations
│   ├── rag.py                      # Gemini and RAG support
│   ├── retriever.py                # Similarity search
│   ├── tools.py                    # Agent tools
│   └── vector_store.py             # ChromaDB access/indexing
│
├── ui_pages/
│   ├── assistant.py                # Financial Assistant
│   ├── dti_calculator.py            # DTI Calculator
│   ├── financial_insights.py       # Debt repayment insights
│   ├── health_dashboard.py         # Financial Health Dashboard
│   ├── personalized_action_plan.py # Personalized Action Plan
│   └── evaluation_dashboard.py     # Evaluation Dashboard
│
├── tests/                          # Automated tests
├── evaluation_results/             # Generated evaluation reports
├── vectorstore/                    # Persistent ChromaDB data
└── finguide_memory.db              # LangGraph conversation checkpoint DB
```

`src/agent_backup.py`, if present, is a backup and is not the active
agent entry point.

## Knowledge base and RAG

The knowledge base uses two CFPB booklets:

1.  `bcfp_your-money-goals_debt_booklet_print.pdf`
2.  `cfpb_ymyg_want-credit-to-work-for-you_booklet_print.pdf`

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  `document_processor.py`             Extracts PDF text, creates chunks,
                                      and retains source metadata.

  `embeddings.py`                     Loads the Hugging Face Sentence
                                      Transformers embedding model.

  `vector_store.py`                   Creates or accesses the persistent
                                      ChromaDB store.

  `retriever.py`                      Runs similarity search and returns
                                      relevant chunks.

  `rag.py`                            Provides LLM/RAG support, including
                                      Gemini initialization.

  `hallucination_guard.py`            Checks retrieval relevance and
                                      citation validity.
  -----------------------------------------------------------------------

The indexed collection was verified during project testing to contain
**96 chunks** with **384-dimensional embeddings**. The `vectorstore/`
folder contains the local ChromaDB persistence data.

## Agent and tools

`src/agent.py` creates the agent using LangChain `create_agent`. The
registered tools are:

  -----------------------------------------------------------------------
  Tool                                Responsibility
  ----------------------------------- -----------------------------------
  `calculate_dti`                     Calculates DTI from supplied
                                      values.

  `search_financial_documents`        Searches the CFPB document
                                      knowledge base.

  `compare_debt_strategies`           Runs the repayment strategy
                                      comparison.
  -----------------------------------------------------------------------

The agent uses a system prompt that emphasizes evidence-grounded
answers, source/page citations, plain language, and acknowledging
insufficient evidence.

## Financial planning and persistence

-   `src/debt_simulator.py` models monthly interest, payments, and
    remaining balances.
-   `src/financial_planner.py` compares Snowball and Avalanche.
-   `src/personalized_planner.py` calculates personalized planning
    indicators.
-   `src/goal_tracker.py` saves and retrieves goal/progress information.

Local persistence is separated by purpose:

  -------------------------------------------------------------------------
  Path                      Purpose                 Git
  ------------------------- ----------------------- -----------------------
  `finguide_memory.db`      LangGraph conversation  Ignore
                            checkpoint state        

  `data/goal_progress.db`   Goal/progress records   Ignore

  `vectorstore/`            ChromaDB index          Ignore

  `evaluation_results/`     Evaluation CSV outputs  Review before
                                                    publishing

  `data/*.pdf`              Source knowledge        Include if needed to
                            documents               reproduce the knowledge
                                                    base
  -------------------------------------------------------------------------

## Evaluation

`src/evaluation.py` provides evaluation routines for retrieval relevance
and groundedness/citation support. The Streamlit evaluation page reads
generated reports from `evaluation_results/`, including:

-   `consolidated_evaluation_report.csv`
-   `groundedness_evaluation.csv`

Evaluation reports are useful quality checks, not proof that every
possible question is answered correctly.

## Installation and setup

### Prerequisites

-   Python 3.13.x
-   Git
-   Google Gemini API key
-   Internet access for Gemini API calls and initial model downloads

### 1. Clone and enter the repository

``` bash
git clone <your-repository-url>
cd FinGuide-AI
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

``` powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux**

``` bash
python3.13 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create `.env` in the project root. Use the variable name that
`src/config.py` or `src/rag.py` reads. For example:

``` env
GOOGLE_API_KEY=your_gemini_api_key
```

If the checked-out configuration reads `GEMINI_API_KEY`, use that
variable name instead. Never commit `.env` or expose the key in source
code.

### 5. Confirm the knowledge-base files

Confirm that both CFPB PDFs listed above exist in `data/`. The
persistent ChromaDB index is stored in `vectorstore/`. For a fresh
clone, run the project's document-ingestion/indexing initialization
before asking document questions; the local vector database is
intentionally not committed to Git.

## Run the application

From the project root, with the virtual environment activated:

``` powershell
streamlit run app.py
```

Open the local URL printed by Streamlit (normally
`http://localhost:8501`). Stop the server with `Ctrl+C` in the terminal.

## Run checks

Compile all Python modules:

``` powershell
python -m compileall -q .
```

Run the test suite:

``` powershell
pytest -q
```

Run one test module:

``` powershell
pytest tests/test_calculator.py -v
```

The project has been smoke-tested by compiling the modules and launching
the Streamlit application. Run the relevant tests again after changing
prompts, retrieval, embeddings, financial calculations, or source
documents.

## Security and data notes

-   Never commit `.env`, API keys, tokens, or credentials.
-   Keep `venv/`, Python caches, local SQLite databases, and
    `vectorstore/` out of Git.
-   The CFPB PDFs are source data required to reproduce the knowledge
    base. Check redistribution rights before publishing them in a public
    repository.
-   Do not commit real users' personal financial information or
    conversation data.
-   Treat evaluation reports as potentially sensitive if they contain
    user-provided questions or data.
-   Back up local SQLite data before deleting or replacing databases.
-   Do not delete `vectorstore/` unless you intend to rebuild the index.

## Limitations

-   Document answers depend on the coverage and quality of the two
    indexed CFPB booklets.
-   Retrieval can miss relevant passages or return imperfect matches.
    Relevance and citation checks reduce risk but cannot guarantee
    correctness.
-   Gemini requires a valid API key and network access.
-   DTI and repayment results depend on accurate user inputs and the
    simulator's assumptions.
-   A repayment simulation is an estimate, not a guarantee of future
    charges or payoff dates.
-   FinGuide AI is an educational support tool, not a substitute for a
    qualified financial professional.

## License

Add the license and attribution terms applicable to the source code and
CFPB documents before publishing or distributing this repository.
