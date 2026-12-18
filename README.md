# FinGuide AI 💰

### Your AI-Powered Personal Finance Assistant

FinGuide AI is an AI-powered financial support application designed to help users understand debt, credit reports, debt-to-income (DTI) ratios, and repayment strategies.

Built using **Python, Streamlit, LangChain, LangGraph, Google Gemini, and Retrieval-Augmented Generation (RAG)**, it combines document-grounded financial assistance with deterministic financial calculations, debt simulations, and personalized planning tools.

> **Disclaimer:** FinGuide AI is an educational support tool, not a financial advisor. Calculations and repayment simulations are estimates based on user-provided information.

---

## 📸 Application Preview

### Financial Assistant
Ask financial questions and receive answers grounded in CFPB reference documents.

![Financial Assistant](screenshots/financial_assistant.png)

### DTI Calculator
Calculate your debt-to-income ratio using gross monthly income and monthly debt payments.

![DTI Calculator](screenshots/dti_calculator.png)

### Financial Insights
Compare Snowball and Avalanche debt repayment strategies.

![Financial Insights](screenshots/financial_insights.png)

### Financial Health Dashboard
Visualize income, expenses, financial obligations, and cash flow.

![Financial Health Dashboard](screenshots/financial_health_dashboard.png)

### Personalized Action Plan
Explore personalized financial planning indicators and track goals.

![Personalized Action Plan](screenshots/personalized_action_plan.png)

---

## 🏗️ System Architecture

![FinGuide AI System Architecture](screenshots/FinGuide%20AI%20System%20Architecture.png)

### Architecture Overview

FinGuide AI follows a **modular monolithic architecture** with separate UI, agent, retrieval, calculation, planning, and persistence components.

The application uses LangChain's `create_agent` API to create the AI agent, while LangGraph provides the underlying execution runtime and SQLite-based conversation checkpointing.

### LangChain vs LangGraph

| Component | Responsibility |
|---|---|
| LangChain `create_agent` | Creates and configures the AI agent |
| LangGraph | Agent execution runtime |
| LangGraph SQLite checkpointer | Persists conversation state |
| Google Gemini | Generates AI responses |
| ChromaDB | Stores and retrieves document embeddings |

The project does not implement a custom hand-written `StateGraph` workflow.

---

## ✨ Key Features

### 1. AI Financial Assistant
- Answers questions about debt management and credit reports.
- Uses Retrieval-Augmented Generation (RAG).
- Retrieves relevant information from CFPB documents.
- Provides source and page citations.
- Includes relevance and citation validation to reduce unsupported answers.

### 2. Debt-to-Income (DTI) Calculator
- Calculates DTI using gross monthly income and monthly debt payments.
- Validates numerical inputs.
- Makes the calculation available through the AI agent as a tool.

**Formula:**

DTI (%) = (Monthly Debt Payments / Gross Monthly Income) × 100

### 3. Financial Insights
- Compares Snowball and Avalanche repayment strategies.
- Calculates estimated interest and repayment amounts.
- Estimates debt payoff duration.
- Visualizes monthly outstanding balances.
- Tracks repayment progress.
- Exports repayment schedules as CSV files.

### 4. Financial Health Dashboard
- Summarizes user-entered income and expenses.
- Displays financial obligations.
- Provides cash-flow insights.

### 5. Personalized Action Plan
- Calculates personalized financial planning indicators.
- Supports financial goal tracking.
- Tracks progress through local persistence.

### 6. Evaluation Dashboard
- Displays retrieval and groundedness evaluation results.
- Supports reviewing document retrieval quality and citation support.

---

## 🔄 How FinGuide AI Works

### Document-Grounded Financial Assistance

1. The user submits a financial question through the Streamlit interface.
2. The assistant page forwards the question to `src/agent.py`.
3. The agent determines whether document retrieval or a supported tool is required.
4. For document-based questions, the retriever searches the ChromaDB collection.
5. Relevant document chunks and source metadata are retrieved.
6. The hallucination guard checks retrieval relevance and citation validity.
7. Google Gemini generates a response using the supplied evidence and agent instructions.
8. The response is returned to the Streamlit interface.

The agent is instructed to use the CFPB evidence, cite sources and page information, avoid unsupported claims, and acknowledge insufficient evidence.

### Debt Repayment Workflow

1. The user enters debt balances, interest rates, and repayment information.
2. The debt simulator calculates monthly interest and payments.
3. The financial planner compares Snowball and Avalanche strategies.
4. The application displays repayment estimates, interest comparisons, and payoff milestones.
5. The user can view progress and export the repayment schedule.

---

## 🧠 RAG Knowledge Base

FinGuide AI uses two Consumer Financial Protection Bureau (CFPB) booklets as its financial knowledge base:

1. `bcfp_your-money-goals_debt_booklet_print.pdf`
2. `cfpb_ymyg_want-credit-to-work-for-you_booklet_print.pdf`

### RAG Pipeline

| Module | Responsibility |
|---|---|
| `document_processor.py` | Extracts PDF text and creates document chunks |
| `embeddings.py` | Initializes the Hugging Face Sentence Transformers embedding model |
| `vector_store.py` | Creates and accesses the persistent ChromaDB store |
| `retriever.py` | Performs similarity search |
| `rag.py` | Provides Gemini and RAG support |
| `hallucination_guard.py` | Checks retrieval relevance and citation validity |

**Knowledge base details:**
- 96 document chunks verified during project testing.
- 384-dimensional embeddings.
- ChromaDB persistent vector storage.
- Source and page metadata retained for citations.

---

## 🤖 AI Agent and Tools

The agent is created using LangChain's `create_agent` API.

It has access to the following tools:

| Tool | Responsibility |
|---|---|
| `calculate_dti` | Calculates debt-to-income ratio |
| `search_financial_documents` | Searches the CFPB document knowledge base |
| `compare_debt_strategies` | Compares Snowball and Avalanche repayment strategies |

The agent uses instructions focused on evidence-grounded answers, source citations, plain-language explanations, and acknowledging insufficient information.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.13 |
| Frontend | Streamlit |
| LLM | Google Gemini |
| AI Agent | LangChain |
| Agent Runtime | LangGraph |
| Embeddings | Hugging Face Sentence Transformers |
| Vector Database | ChromaDB |
| PDF Processing | PyPDF |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Persistence | SQLite |
| Testing | Pytest |

---

## 📂 Project Structure

```text
FinGuide-AI/
│
├── app.py
├── common.py
├── layout.py
├── styles.py
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── bcfp_your-money-goals_debt_booklet_print.pdf
│   └── cfpb_ymyg_want-credit-to-work-for-you_booklet_print.pdf
│
├── src/
│   ├── agent.py
│   ├── calculator.py
│   ├── config.py
│   ├── debt_simulator.py
│   ├── document_processor.py
│   ├── embeddings.py
│   ├── evaluation.py
│   ├── financial_planner.py
│   ├── goal_tracker.py
│   ├── hallucination_guard.py
│   ├── personalized_planner.py
│   ├── rag.py
│   ├── retriever.py
│   ├── tools.py
│   └── vector_store.py
│
├── ui_pages/
│   ├── assistant.py
│   ├── dti_calculator.py
│   ├── evaluation_dashboard.py
│   ├── financial_insights.py
│   ├── health_dashboard.py
│   └── personalized_action_plan.py
│
├── tests/
│   ├── test_calculator.py
│   ├── test_debt_simulator.py
│   ├── test_financial_planner.py
│   ├── test_goal_tracker.py
│   ├── test_personalized_planner.py
│   └── test_personalized_planner_validation.py
│
├── evaluation_results/
│   ├── consolidated_evaluation_report.csv
│   └── groundedness_evaluation.csv
│
└── screenshots/
    ├── FinGuide AI System Architecture.png
    ├── financial_assistant.png
    ├── dti_calculator.png
    ├── financial_insights.png
    ├── financial_health_dashboard.png
    └── personalized_action_plan.png
```

Local-only files such as `.env`, SQLite databases, `vectorstore/`, and the Python virtual environment are excluded through `.gitignore`.

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.13.x
- Git
- Google Gemini API key
- Internet connection for API access and initial model downloads

### 1. Clone the repository

```bash
git clone https://github.com/Chetansk134/FinGuide-AI.git
cd FinGuide-AI
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3.13 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add your Gemini API key using the environment variable name expected by your project configuration.

For example:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

If your configuration reads `GEMINI_API_KEY` instead, use that name.

**Never commit your `.env` file or expose your API key publicly.**

### 5. Prepare the knowledge base

Ensure that both CFPB PDF documents are available in the `data/` directory.

The ChromaDB vector index is stored locally in `vectorstore/` and is intentionally excluded from Git.

For a fresh installation, initialize the document-ingestion and indexing process using the project's existing implementation before asking document-based questions.

---

## ▶️ Run the Application

From the project root, with the virtual environment activated:

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal:

```text
http://localhost:8501
```

To stop the application, press `Ctrl + C` in the terminal.

---

## 🧪 Testing

Compile the Python modules:

```bash
python -m compileall -q .
```

Run the complete test suite:

```bash
pytest -q
```

Run an individual test module:

```bash
pytest tests/test_calculator.py -v
```

The application has been smoke-tested by compiling the modules and launching the Streamlit interface. Re-run relevant tests after modifying calculations, retrieval, embeddings, prompts, or source documents.

---

## 📊 Evaluation

The project includes retrieval and groundedness evaluation routines.

Generated evaluation reports include:

- `consolidated_evaluation_report.csv`
- `groundedness_evaluation.csv`

These reports help inspect retrieval relevance and evidence support. They are quality checks, not a guarantee that every possible question will be answered correctly.

---

## 🔐 Security and Data Considerations

- Never commit API keys, credentials, or `.env` files.
- Keep virtual environments, local databases, and ChromaDB persistence files out of Git.
- Check redistribution rights before publishing source PDF documents.
- Do not commit real users' personal financial information or private conversations.
- Review generated evaluation reports before publishing them.
- Back up local SQLite databases before deleting or replacing them.

---

## ⚠️ Limitations

- Financial document answers depend on the coverage and quality of the indexed CFPB booklets.
- Retrieval may miss relevant passages or return imperfect matches.
- Relevance and citation checks reduce risk but cannot guarantee correctness.
- Google Gemini requires a valid API key and network connection.
- DTI calculations and repayment simulations depend on accurate user inputs.
- Repayment simulations are estimates, not guarantees of future charges or payoff dates.
- FinGuide AI is an educational support tool and does not replace qualified financial advice.

---

## 🚀 Future Improvements

Potential areas for future development include:

- Expanding the financial knowledge base.
- Improving retrieval and evaluation quality.
- Adding more financial planning tools.
- Enhancing personalized financial recommendations.
- Improving automated testing and deployment.

---

## 👨‍💻 Author

**Chetansk134**

GitHub: [@Chetansk134](https://github.com/Chetansk134)

**Project:** [FinGuide-AI](https://github.com/Chetansk134/FinGuide-AI)

---

## 📄 License

Add an appropriate software license and attribution terms for the source documents before distributing this project.

