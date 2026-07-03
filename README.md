````markdown
# RepoIntel-AI

RepoIntel-AI is an advanced AI-powered static analysis pipeline that transforms GitHub URLs into comprehensive architectural insights. By combining deep code parsing, graph theory, and Large Language Models (LLMs), it automates the process of understanding and onboarding to new Python codebases.

## Features

- **Automated Repository Acquisition:** Seamlessly clones GitHub repositories using GitPython with integrated error handling and slugification.
- **Deep Static Analysis:** Utilizes Python AST (Abstract Syntax Tree) to extract high-fidelity structural data (classes, methods, and imports) without code execution.
- **Dependency Graph Mapping:** Constructs directed graphs via NetworkX to visualize internal module relationships and hierarchy.
- **Health & Quality Metrics:** Integrates Radon to calculate Cyclomatic Complexity and Maintainability Indices, identifying critical "technical debt hotspots."
- **AI-Driven Summarization:** Leverages LLMs (Groq/OpenAI) to generate executive-level architectural summaries and actionable refactoring suggestions.
- **Interactive Dashboard:** A full-featured Streamlit UI with real-time Plotly visualizations for metrics and dependency distributions.

## Project Structure

```text
RepoIntel-AI/
├── backend/
│   ├── services/
│   │   ├── cloner.py        # Phase 1: Git acquisition logic
│   │   ├── scanner.py       # Phase 2: File system traversal
│   │   ├── parser.py        # Phase 3: AST parsing & extraction
│   │   ├── graph_builder.py # Phase 4: NetworkX dependency mapping
│   │   ├── metrics.py       # Phase 5 & 6: Radon complexity logic
│   │   └── llm_engine.py    # Phase 7: AI prompt & API integration
│   └── main.py              # FastAPI orchestrator & endpoints
├── dashboard/
│   └── app.py               # Phase 8: Streamlit UI & Visualizations
├── data/
│   └── repositories/        # Local storage for cloned codebases
├── .env                     # API Keys & Configuration (Local only)
├── .gitignore               # Ensures data/ and .env are not tracked
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
```

## Workflow

- **Input:** User provides a GitHub URL via the Streamlit Sidebar.
- **Clone:** FastAPI triggers the backend to clone the repo into a deterministic local path.
- **Scan:** The system traverses the directory, filtering for .py files and collecting metadata.
- **Parse:** The AST walker extracts structural components and import relationships.
- **Compute:** The metrics engine calculates complexity scores and maps the dependency graph.
- **Summarize:** Raw metrics and graph data are packaged into a structured prompt for the LLM.
- **Visualize:** The Dashboard renders metrics cards, bar charts, and the AI architecture report.

## Use Cases

- **Developer Onboarding:** Quickly understand a new microservice's structure and tech stack.
- **Code Review Automation:** Identify the most complex and "risky" files in a Pull Request.
- **Architectural Auditing:** Map out how modules interact to identify circular dependencies or tight coupling.
- **Technical Debt Assessment:** Use maintainability scores to prioritize refactoring efforts.

## Installation & Setup

### 1. Prerequisites

- Python 3.10+
- Git installed on your system
- An API Key (Groq or OpenAI)

### 2. Setup

```bash
# Clone this repository
git clone https://github.com/sreeja01-11/RepoIntel-AI.git
cd RepoIntel-AI

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the root directory:

```text
GROQ_API_KEY=your_gsk_key_here
LLM_MODEL=llama-3.1-8b-instant
```

### 4. Running the Application

Open two terminals:

**Terminal 1 (Backend):**

```bash
uvicorn backend.main:app --reload
```

**Terminal 2 (Dashboard):**

```bash
streamlit run dashboard/app.py
```

### Current Limitations

- **Language Scope:** Currently specialized for Python (.py) files only.
- **Processing:** Analysis is synchronous; large repositories may hit request timeouts.
- **Persistence:** Results are volatile and not currently stored in a permanent database.

### Future Roadmap

- **RAG Implementation:** Integrate FAISS vector database to allow users to "chat" with the codebase.
- **Multi-Language Support:** Adding parsers for JavaScript, Go, and TypeScript.
- **Asynchronous Processing:** Implementing Celery & Redis for background analysis of large-scale monorepos.
- **Historical Analysis:** Tracking how complexity scores change across different Git commits.
````