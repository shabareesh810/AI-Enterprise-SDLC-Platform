# AI-Powered Enterprise SDLC Automation Platform

An AI-powered software engineering platform that transforms
natural language requirements into runnable software prototypes
through specialized AI agents, LangGraph orchestration,
Retrieval-Augmented Generation (RAG), and Model Context
Protocol (MCP).

**Version:** 4.2  
**Status:** Verified Academic Research Prototype

## Overview

The platform automates multiple stages of the Software
Development Life Cycle, from requirement analysis to
application generation, testing, validation and delivery.

Users describe their software requirements through a React
dashboard. Specialized AI agents analyze the requirements
and generate structured specifications, which are converted
into functional software applications.

Generated applications include a React frontend, FastAPI
backend, SQLite database, business operations, automated
tests and installation documentation.

## Key Features

- Natural language requirement analysis
- Multi-agent AI orchestration using LangGraph
- Requirement coverage verification
- RAG-assisted technology recommendations
- Automated architecture and database design
- Development roadmap generation
- Functional application code generation
- Dynamic CRUD operations
- Business rule validation
- Foreign key relationship dropdowns
- Persistent SQLite database storage
- Automated backend smoke testing
- Frontend production build verification
- Seven-tool MCP validation
- SHA-256 archive integrity verification
- Approval-controlled ZIP downloads
- Checkpoint-based agent execution

## System Architecture

```mermaid
flowchart TD
    A[User Project Idea] --> B[React Dashboard]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Orchestrator]
    D --> E[Requirement Analysis]
    E --> F[Requirement Coverage]
    F --> G[Project Planning]
    G --> H[System Architecture]
    H --> I[Technology Stack Agent]
    J[RAG Knowledge Base] --> I
    I --> K[Database Design]
    K --> L[Development Roadmap]
    L --> M[Application Specification]
    M --> N[Functional Project Builder]
    N --> O[Project ZIP Archive]
    O --> P[MCP Validation Server]
    P --> Q{Validation Passed?}
    Q -->|Yes| R[Archive Approval]
    Q -->|No| S[Reject Delivery]
    R --> T[Verified ZIP Download]
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| AI Orchestration | LangGraph |
| LLM Integration | Groq |
| Knowledge Retrieval | RAG, ChromaDB |
| Embeddings | Sentence Transformers |
| Validation | Model Context Protocol |
| Data Validation | Pydantic |
| Generated Database | SQLite, SQLAlchemy |
| Testing | Pytest, HTTPX |
| Archive Verification | SHA-256 |

## Supported Business Operations

The functional application generator supports six
configurable business operation types:

1. Record creation
2. Conditional record creation
3. Status transitions
4. Numeric adjustments
5. Filtered record retrieval
6. Aggregate calculations

These operation types can be configured for different
application domains through AI-generated specifications.

## MCP Validation

Generated project archives undergo seven validation checks.

| Tool | Responsibility |
|---|---|
| verify_project_zip | Archive integrity and source consistency |
| validate_python_code | Python syntax verification |
| validate_database_schema | Database metadata validation |
| inspect_project_files | Required file verification |
| validate_business_operations | Business operation metadata validation |
| validate_backend_runtime | Automated backend smoke tests |
| validate_frontend_build | Dependency installation and production build |

The validation system links its reports to the SHA-256
fingerprint of the verified project archive.

Downloads are permitted only when the required validation
checks and archive approval requirements are satisfied.

## Project Structure

```text
AI-Enterprise-SDLC-Platform/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── core/
│   │   ├── graph/
│   │   ├── mcp/
│   │   ├── rag/
│   │   ├── schemas/
│   │   ├── templates/
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── package.json
│   └── package-lock.json
├── docs/
└── README.md
```

## Installation

### Prerequisites

- Python 3.12
- Node.js compatible with Vite 8
- npm
- Groq API key
- Internet connectivity for AI requests and dependency downloads

### Backend Setup

```bash
cd backend

python3 -m venv venv

source venv/bin/activate

python -m pip install -r requirements.txt
```

Create your local environment configuration:

```bash
cp .env.example .env
```

Edit `.env` and configure:

```env
GROQ_API_KEY=your_groq_api_key
MODEL_NAME=openai/gpt-oss-20b
```

Never commit API keys or private credentials.

### Initialize the RAG Knowledge Base

From the backend directory, execute:

```bash
python -m app.rag.index_knowledge
```

The indexer processes the architecture, development,
security and technology standards stored in `knowledge_base/`.

It uses the `sentence-transformers/all-MiniLM-L6-v2`
embedding model and creates a local ChromaDB vector store.

The first execution may require an internet connection
to download the embedding model.

The generated vector database is excluded from Git
and can be rebuilt locally.

Start the backend:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### Frontend Setup

Open a separate terminal:

```bash
cd frontend

npm ci

npm run dev -- --host localhost --port 5173
```

Open the application:

http://localhost:5173

Backend API documentation:

http://127.0.0.1:8001/docs

## Usage

1. Open the main dashboard.
2. Enter a detailed software project idea.
3. Select Generate Application.
4. Wait for the AI workflow to complete.
5. Review the generated SDLC specifications.
6. Inspect the MCP validation results.
7. Download the approved project ZIP.
8. Extract the archive and follow its README instructions.
9. Launch the generated backend and frontend.

## Verified Application Examples

### Inventory Management System

- Product, category and supplier management
- Stock increase and decrease
- Insufficient stock prevention
- Foreign key validation
- Product availability management
- Filtered records and aggregate calculations

### College Library Management System

- Book and member registration
- Borrowing record creation
- Book return status updates
- Available copy adjustments
- Member-specific borrowing retrieval
- Aggregate available copy calculations
- Duplicate ISBN and email prevention
- Date and foreign key validation

## Experimental Results

| Verification | Observed Result |
|---|---|
| Inventory functional tests | 28/28 passed |
| Library functional tests | 27/27 passed |
| Library persistence tests | 4/4 passed |
| Library browser business operations | 8/8 demonstrated |
| Library MCP validation | 7/7 passed |
| Archive validator regression | 15/15 passed |
| Archive approval regression | 23/23 passed |
| Archive download regression | 18/18 passed |
| Library ZIP integrity | 23/23 files verified |
| Final stable backup | 93 files verified |
| Main frontend ESLint errors | 0 |
| Main frontend npm audit | 0 reported vulnerabilities |

These results represent the tested application examples
and development environment, rather than guarantees
for every possible generated application.

## Security and Reliability

- Archive path traversal checks
- Duplicate archive entry detection
- Symbolic link rejection
- Archive size and file count restrictions
- Source and archive consistency checks
- SHA-256 fingerprint verification
- Archive-bound validation reports
- Approval-controlled project downloads
- Temporary runtime validation workspaces
- Dependency lock files for generated frontends

## Limitations

- Application generation is restricted to supported
  entities, relationships and business operation types.
- Arbitrary production-grade software generation
  is not guaranteed.
- Runtime validation does not provide a fully isolated
  production-grade execution sandbox.
- Generated backend tests provide smoke-test coverage,
  not comprehensive verification of every business rule.
- Multi-entity atomic business transactions are not
  automatically generated.
- Library issuing and returning operations do not
  automatically adjust available book copies.
- AI-generated specifications require human review.
- External integrations, authentication, payment systems
  and deployment automation require further development.
- Dependency audits reflect the time of testing.
- Independent clean-environment Python installation
  requires further verification.

## Future Enhancements

- Container-isolated runtime execution
- Automated requirement-specific test generation
- Advanced multi-entity business transactions
- Authentication and role-based authorization
- CI/CD integration
- Cloud deployment automation
- Broader application generation capabilities
- Continuous security and dependency monitoring

## Academic Project

**Project Title:** AI-Powered Enterprise SDLC Automation Platform

**Institution:** Sphoorthy Engineering College

**Department:** Artificial Intelligence and Machine Learning

**Academic Year:** 2026–2027

Developed as a final-year B.Tech major project to demonstrate
the integration of Multi-Agent AI, LangGraph, RAG and MCP
for automated software engineering.

