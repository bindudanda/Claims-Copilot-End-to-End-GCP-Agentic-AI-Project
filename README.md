# Claims Copilot – End-to-End Agentic AI Project (GCP)

## Project Overview

Claims Copilot is an end-to-end Agentic AI proof of concept (POC)
designed for Palmetto Harbor Mutual (PHM), a fictional insurance
company.

The project aims to assist insurance claims adjusters in retrieving
claim information, understanding policy coverage, analyzing insurance
documents, and identifying cases that require human review.

The solution leverages Google Cloud Platform (GCP), Generative AI,
Retrieval-Augmented Generation (RAG), Model Context Protocol (MCP),
and LangGraph to deliver accurate, context-aware, and explainable
responses.

By combining structured insurance data with unstructured policy
documents, Claims Copilot aims to improve operational efficiency,
support decision-making, and reduce manual research.

**Project Status:** Implementation roadmap based on the GCP Build Bible.

## Project Objectives

- Develop an end-to-end Agentic AI solution using Google Cloud Platform.
- Implement a Bronze, Silver, and Gold medallion architecture.
- Process, clean, validate, and transform structured insurance data.
- Extract and process information from insurance policy documents.
- Implement Retrieval-Augmented Generation (RAG).
- Develop MCP servers for secure data and knowledge retrieval.
- Build an intelligent agent using LangGraph and Vertex AI Gemini.
- Implement policy citations and human-in-the-loop escalation.
- Develop an interactive chat interface for claims adjusters.
- Implement automated testing, evaluation, and monitoring.
- Deploy the application using Google Cloud Run and GitHub Actions.

## Solution Architecture

The solution consists of two primary data processing layers:

1. Structured Data Layer
2. Unstructured Data and Knowledge Layer

Both layers provide information to the AI agent through MCP tools.

```mermaid
flowchart TD
    A[Structured Data - CSV and CDC] --> B[Cloud Storage - Bronze]
    B --> C[Python Data Processing]
    C --> D[Cloud Storage - Silver]
    D --> E[Cloud Storage - Gold]
    E --> F[Cloud SQL - PostgreSQL]

    G[Unstructured Data - PDFs] --> H[Cloud Storage - Docs]
    H --> I[Document AI Layout Parser]
    I --> J[Document Chunking]
    J --> K[Vertex AI Embeddings]
    K --> L[PostgreSQL - pgvector]

    F --> M[MCP - Claims Database]
    L --> N[MCP - Policy Search]

    M --> O[LangGraph AI Agent]
    N --> O
    P[Vertex AI Gemini] <--> O
    O --> Q[MCP - Human Escalation]
    Q --> F
    O <--> R[Streamlit Chat Interface]
    O --> S[LangSmith Evaluation]
```

## Technology Stack

| Component | Technology |
|---|---|
| Cloud Platform | Google Cloud Platform (GCP) |
| Programming Language | Python 3.11+ |
| Data Storage | Google Cloud Storage |
| Data Processing | Pandas, PyArrow |
| Relational Database | Cloud SQL for PostgreSQL |
| Vector Database | pgvector |
| Document Processing | Google Cloud Document AI |
| Generative AI | Vertex AI Gemini |
| Embedding Model | Vertex AI Embeddings |
| Alternative Search | Vertex AI Search / Agent Search |
| Agent Orchestration | LangGraph |
| AI Framework | LangChain |
| Tool Integration | Model Context Protocol (MCP) |
| User Interface | Streamlit |
| Evaluation and Tracing | LangSmith |
| Secret Management | Google Secret Manager |
| Authentication | Google Cloud IAM |
| Containerization | Docker |
| Deployment | Google Cloud Run |
| CI/CD | GitHub Actions |
| Scheduling | Cloud Scheduler, Cloud Run Jobs |
| Monitoring | Cloud Logging and Cloud Monitoring |
| Version Control | Git and GitHub |

## Dataset Overview

The project uses the Palmetto Harbor Mutual (PHM) POC dataset.

The dataset contains synthetic insurance policies, claims, customer
information, payments, reserves, adjuster notes, and insurance
documents.

The dataset snapshot date is June 30, 2026.

| Dataset Component | Record Count |
|---|---:|
| Relational Tables | 15 |
| Insurance Policies | 545 |
| Insurance Claims | 15,000 |
| Policyholders | 330 |
| Adjusters | 250 |
| Claim Payments | 35,132 |
| Claim Reserves | 81,682 |
| Claim Notes | 43,539 |
| PDF Documents | 132 |
| Reference RAG Chunks | 203 |
| Planted Data Quality Issues | 1,799 |
| CDC Inserts | 50 |
| CDC Updates | 60 |

All data included in this dataset is synthetic and intended for
educational and proof-of-concept purposes.

## Data Model

The structured dataset consists of the following 15 relational tables.

| Table Name | Records | Description |
|---|---:|---|
| product | 6 | Insurance product information |
| coverage_type | 40 | Insurance coverage types |
| peril | 26 | Causes of insurance losses |
| policy_form | 30 | Policy forms and editions |
| catastrophe_event | 12 | Fictional catastrophe events |
| insured | 330 | Policyholder information |
| adjuster | 250 | Claims adjuster information |
| policy | 545 | Insurance policy details |
| policy_coverage | 3,456 | Coverage limits and deductibles |
| policy_endorsement | 566 | Policy endorsements |
| claim | 15,000 | Insurance claim details |
| claim_coverage | 18,152 | Claim coverage decisions |
| claim_reserve | 81,682 | Claim reserve history |
| claim_payment | 35,132 | Claim payment transactions |
| claim_note | 43,539 | Claims adjuster notes |

The Entity Relationship Diagram (ERD) is available in the supplied
dataset as `ERD.png`.

## Dataset Folder Structure

```text
poc_dataset/
│
├── bronze/
│   ├── csv/
│   ├── cdc_day1_2026-07-01/
│   │   └── claim_changes.csv
│   └── data_quality_answer_key.csv
│
├── gold/
│   ├── csv/
│   ├── parquet/
│   ├── claims_poc.db
│   └── row_counts.json
│
├── docs/
│   ├── PDF document folders
│   ├── doc_catalog.csv
│   └── doc_manifest.csv
│
├── rag/
│   ├── chunks.jsonl
│   └── retrieval_test_questions.csv
│
├── sql/
│   └── schema_postgres.sql
│
├── guides/
│   ├── MEDALLION_GUIDE.md
│   └── CHUNKING_GUIDE.md
│
├── generator/
├── ERD.png
└── README.md
```

The supplied Gold dataset serves as a reference for validating
the data transformation pipeline.

The SQLite database supports local prototyping, while Cloud SQL
for PostgreSQL is the target GCP database.

## Structured Data Layer

The structured data layer follows the Medallion Architecture
consisting of Bronze, Silver, and Gold layers.

### Bronze Layer – Raw Data

The Bronze layer stores raw data in its original format.

- Upload raw CSV files to Google Cloud Storage.
- Preserve the original source data without modifications.
- Store Change Data Capture (CDC) files.
- Capture ingestion timestamps and source file information.
- Maintain raw data for auditing and reprocessing.

### Silver Layer – Cleaned and Validated Data

The Silver layer transforms raw data into standardized,
validated, and reliable data.

Data transformation activities include:

- Removing duplicate records.
- Standardizing date formats.
- Converting data types.
- Cleaning monetary values.
- Standardizing text and status codes.
- Validating primary and foreign keys.
- Identifying invalid and orphan records.
- Quarantining records with data quality issues.
- Masking Personally Identifiable Information (PII).
- Applying CDC changes in LSN order.

The supplied data quality answer key is used to evaluate the
effectiveness of the cleaning process.

### Gold Layer – Business-Ready Data

The Gold layer contains trusted data ready for business
applications and AI consumption.

- Generate cleaned and validated relational tables.
- Store processed data in Parquet format.
- Load the 15 tables into Cloud SQL for PostgreSQL.
- Implement primary and foreign key constraints.
- Create agent-friendly database views.
- Perform financial reconciliation and data quality checks.

The following database views will be created:

- `v_claim_summary`
- `v_policy_coverage`

## Unstructured Data and Knowledge Layer

The knowledge layer processes insurance documents and makes their
content available to the AI agent through semantic and keyword search.

### Document Types

The dataset contains 132 PDF documents, including:

| Document Type | Count |
|---|---:|
| Policy Declarations | 50 |
| Endorsements | 20 |
| Claim Denial Letters | 20 |
| Standard Operating Procedures (SOPs) | 12 |
| Policy Forms | 10 |
| Claim Acknowledgment Letters | 10 |
| Catastrophe Bulletins | 5 |
| Scanned Declarations | 3 |
| Scanned Letters | 2 |
| **Total** | **132** |

### Document Processing Workflow

1. Upload eligible PDF documents to Google Cloud Storage.
2. Extract document content using Document AI Layout Parser.
3. Perform Optical Character Recognition (OCR) on scanned documents.
4. Divide documents into section-based chunks.
5. Enrich document chunks with metadata.
6. Generate vector embeddings using Vertex AI.
7. Store embeddings and metadata in PostgreSQL using pgvector.
8. Implement semantic and keyword-based hybrid search.
9. Retrieve relevant policy sections based on user questions.
10. Provide source citations with generated responses.

Policy declarations are excluded from the vector index to protect
PII and avoid duplicating information available in relational tables.

Claim letters and claim notes must be sanitized and restricted
to the relevant claim.

## Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation enables the AI agent to generate
responses grounded in relevant insurance documents.

The RAG pipeline will support:

- Document extraction and OCR.
- Section-based document chunking.
- Context-aware embeddings.
- Vector similarity search.
- Keyword search.
- Hybrid retrieval using Reciprocal Rank Fusion (RRF).
- Policy form and edition filtering.
- Retrieval of the top five relevant chunks.
- Document and section-level citations.
- Retrieval quality evaluation.

The knowledge index will store metadata such as:

- Document ID
- Document type
- Product code
- Policy form number
- Edition date
- Section title
- Chunk content
- Vector embedding

The primary knowledge index will be implemented in PostgreSQL
using pgvector. Vertex AI Search can be evaluated as an
alternative approach.

## Model Context Protocol (MCP)

MCP provides a standardized interface that allows the AI agent
to interact with external data sources and tools.

The following MCP tools will be implemented:

| MCP Tool | Purpose |
|---|---|
| get_claim_status | Retrieve claim information from PostgreSQL |
| search_policy | Retrieve relevant policy documents and sections |
| create_review_task | Create a task for human review |

The MCP servers will use validated inputs, parameterized queries,
restricted database permissions, and logging.

## Agentic AI Layer

The AI agent will be implemented using LangGraph and
Vertex AI Gemini.

The agent will:

1. Receive the user's question.
2. Identify the claim number or policy-related intent.
3. Retrieve structured claim information when required.
4. Evaluate escalation rules.
5. Retrieve relevant policy documents through MCP tools.
6. Generate a grounded response using retrieved information.
7. Include policy section citations.
8. Apply response guardrails.
9. Escalate complex or high-risk claims for human review.

### Human-in-the-Loop Escalation

The agent will escalate claims under conditions such as:

- Attorney representation.
- Fraud score greater than or equal to 0.80.
- Litigation involvement.
- Claim amounts exceeding an adjuster's authority.

Escalation rules will be implemented directly in Python rather
than relying solely on the language model.

The AI agent will not independently approve payments or deny
insurance coverage.

## User Interface

The application will provide a Streamlit-based chat interface
for claims adjusters.

Key features include:

- Interactive question-and-answer interface.
- Claim information retrieval.
- Policy coverage explanations.
- Source documents and citations.
- Human escalation notifications.
- User feedback collection.
- Clear responses when sufficient information is unavailable.

## Project Team Structure and Responsibilities

The implementation is divided into six functional groups.

| Group | Responsibility | Build Bible Steps |
|---|---|---|
| G1 – Data Engineering | Data ingestion, medallion architecture, data transformation and validation | 18–29 |
| G2 – RAG and Knowledge Layer | Document processing, chunking, embeddings and vector search | 30–39 |
| G3 – Agentic AI | LangGraph agent, Gemini integration, escalation and guardrails | 43–46 |
| G4 – MCP Integration | MCP servers, database tools, policy search and escalation tools | 40–42 |
| G5 – Cloud and Platform | GCP services, IAM, infrastructure, CI/CD and deployment | 7–17, 50–54 |
| G6 – Evaluation and UI | LangSmith, evaluation metrics, testing and Streamlit UI | 47–49 and ongoing |
| All Groups | Project orientation, collaboration and final demonstration | 1–6, 55 |

Each group will collaborate with other teams through clearly defined
data, API, tool, and evaluation contracts.

## Proposed Project Folder Structure

```text
phm-claims-copilot-gcp/
│
├── data_pipeline/
│   ├── ingestion/
│   ├── transformations/
│   ├── validation/
│   └── gold/
│
├── knowledge/
│   ├── extraction/
│   ├── chunking/
│   ├── embeddings/
│   └── retrieval/
│
├── mcp_servers/
│   ├── claims_db/
│   ├── policy_search/
│   └── escalation/
│
├── agent/
├── evals/
├── ui/
├── infra/
├── docs/
│
├── .github/
│   └── workflows/
│
├── requirements.txt
├── config.py
├── .env.example
├── .gitignore
├── Dockerfile
└── README.md
```

## Project Implementation Roadmap

The project follows the 55-step GCP Build Bible.

| Phase | Description | Steps |
|---|---|---|
| Phase 0 | Project Orientation | 1–6 |
| Phase 1 | GCP Environment Setup | 7–13 |
| Phase 2 | Development Environment Setup | 14–17 |
| Phase 3 | Structured Data Layer | 18–29 |
| Phase 4 | Knowledge and RAG Layer | 30–39 |
| Phase 5 | Agent and MCP Development | 40–46 |
| Phase 6 | Evaluation and User Interface | 47–49 |
| Phase 7 | Deployment and Operations | 50–55 |

## Getting Started

### Prerequisites

- Google Cloud Platform account
- GCP project with billing enabled
- Google Cloud CLI
- Python 3.11 or later
- Git
- Visual Studio Code
- GitHub account
- PHM POC dataset
- GCP Build Bible

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd phm-claims-copilot-gcp
```

### Step 2: Create a Python Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For macOS or Linux:

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

Once the project requirements file is created, run:

```bash
pip install -r requirements.txt
```

### Step 4: Authenticate with Google Cloud

```bash
gcloud auth login
gcloud auth application-default login
```

Set the active Google Cloud project:

```bash
gcloud config set project <PROJECT_ID>
```

### Step 5: Configure the GCP Environment

Configure the required Google Cloud resources:

- Cloud Storage buckets for Bronze, Silver, Gold and Docs.
- Cloud SQL for PostgreSQL.
- pgvector extension.
- Document AI Layout Parser.
- Vertex AI Gemini and embedding models.
- Secret Manager.
- IAM roles and service accounts.
- Cloud Run.
- Cloud Scheduler.
- Cloud Logging and Cloud Monitoring.
- Billing budgets and alerts.

### Step 6: Configure Environment Variables

Create a `.env.example` file with the following configuration:

```env
PROJECT=your-project-id
REGION=us-central1
BUCKET_PREFIX=your-unique-bucket-prefix
SQL_INSTANCE=your-project-id:us-central1:your-sql-instance
DB_NAME=phm
DB_USER=your-iam-database-user
DOCAI_LOCATION=us
DOCAI_PROCESSOR=your-layout-parser-id
EMBED_MODEL=gemini-embedding-001
CHAT_MODEL=your-supported-gemini-flash-model-id
```

Use supported model IDs available at implementation time.

Sensitive credentials must be managed through Google Secret Manager
and must not be committed to GitHub.

## Testing and Evaluation

The application will be evaluated using automated testing,
data quality checks, retrieval tests, and LangSmith evaluations.

### Data Quality Testing

- Primary key uniqueness.
- Foreign key integrity.
- Duplicate record detection.
- Data type validation.
- Financial reconciliation.
- CDC validation.
- PII masking validation.

### AI and RAG Evaluation

- Retrieval accuracy.
- Answer correctness.
- Groundedness.
- Citation accuracy.
- Escalation accuracy.
- Unanswerable question handling.
- Response latency.

### Success Criteria

| Metric | Target |
|---|---|
| Foreign Key Violations | 0 |
| Financial Reconciliation | All checks pass |
| Unmasked SSNs | 0 |
| Retrieval Recall@5 | At least 90% |
| Answer Groundedness | At least 95% |
| Citation Accuracy | At least 98% |
| Missed Escalations | 0 |
| Response Latency | Less than 5 seconds |

These metrics represent the project targets and will be verified
during implementation and testing.

## Sample Use Cases

Claims adjusters will be able to ask questions such as:

- What is the status of claim CLM-0001001?
- Is the flood loss on claim CLM-0006369 covered?
- What deductible applies to this policy?
- What are the applicable policy exclusions?
- What is the total amount paid for a claim?
- Does this claim require human review?
- What endorsements apply to this policy?
- Which policy section supports the coverage explanation?

## Security and Governance

The project will implement the following security practices:

- Role-based access control using Google Cloud IAM.
- Least-privilege service accounts.
- Secure secret management using Secret Manager.
- Personally Identifiable Information (PII) masking.
- Restricted database access.
- Parameterized SQL queries.
- Secure MCP tool integration.
- Authenticated application access.
- Human-in-the-loop review.
- Audit logging and monitoring.
- No hardcoded credentials or service account keys.

## Deployment and CI/CD

The application will be containerized using Docker and deployed
to Google Cloud Run.

GitHub Actions will be used to automate:

- Code validation.
- Unit and integration testing.
- Data quality checks.
- AI evaluation gates.
- Application builds.
- Deployment to Google Cloud Run.

Workload Identity Federation will be used for secure,
keyless authentication between GitHub Actions and GCP.

Cloud Scheduler and Cloud Run Jobs will support scheduled
CDC processing and knowledge index updates.

## Expected Outcomes

- A scalable, cloud-based Agentic AI claims assistant.
- A reliable and validated insurance data pipeline.
- A searchable insurance policy knowledge base.
- Accurate and explainable AI-generated responses.
- Secure integration between structured and unstructured data.
- Automated escalation of claims requiring human review.
- Improved efficiency for insurance claims adjusters.
- Automated testing, deployment, and monitoring.

## References

- GCP Build Bible.html
- PHM_POC_dataset.zip
- PHM POC Dataset README
- Medallion Architecture Guide
- Document Chunking Guide
- PostgreSQL Database Schema
- Entity Relationship Diagram (ERD)

## Disclaimer

This project is developed for educational and proof-of-concept
purposes.

Palmetto Harbor Mutual is a fictional insurance company, and all
provided insurance data is synthetic.

Claims Copilot is intended to assist insurance claims adjusters
and does not replace professional judgment or authorized
insurance decisions.
