
# ProductCare-AI – Customer Support Multi-Agent System

A multi-agent customer support and escalation system using CrewAI, LangGraph, Retrieval-Augmented Generation (RAG), A2A Protocol, and n8n.

## Overview

ProductCare-AI automates customer enquiry processing by combining multiple AI agents, document-based knowledge retrieval, independent policy verification, and human approval.

The system generates evidence-based responses, detects conflicting policies, and escalates unreliable answers for supervisor review. Customer emails are sent only after human approval.

## Features

- Multi-agent collaboration using CrewAI.
- Customer enquiry classification.
- Document-based RAG using ChromaDB.
- Source and page-level citations.
- Conditional workflow orchestration using LangGraph.
- Independent specialist communication using A2A Protocol.
- Policy conflict detection.
- Evidence and citation validation.
- Human-in-the-loop approval and rejection.
- Persistent enquiry storage using SQLite.
- REST API using FastAPI.
- Automated customer enquiry processing using n8n.
- SMTP-based email delivery.
- Failed email retry mechanism.
- Duplicate email delivery protection.
- Safe escalation when the A2A specialist is unavailable.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Application development |
| CrewAI | Multi-agent collaboration |
| LangGraph | Workflow orchestration |
| Ollama | Local LLM execution |
| Gemma3:4b | Language model |
| nomic-embed-text | Document embeddings |
| ChromaDB | Vector database |
| PyPDF | PDF document processing |
| A2A SDK | Agent-to-agent communication |
| FastAPI | REST API |
| SQLite | Persistent storage |
| n8n | Workflow automation |
| Docker | Running n8n |
| SMTP | Email delivery |

## AI Agents

### 1. Query Classifier

Classifies incoming customer enquiries into categories such as:

- Product
- Billing
- Refund
- Support

### 2. Support Specialist

Retrieves relevant information from the knowledge base and generates customer responses with document citations.

### 3. Policy Reviewer

Reviews generated responses for policy compliance, conflicting information, unsupported claims, and missing evidence.

### Independent A2A Policy Specialist

Runs as a separate service and communicates with the primary application through the A2A Protocol.

Provides independent policy analysis and recommends escalation when necessary.

## System Architecture

The architecture diagram is available in:

[System Architecture](diagrams/architecture.md)

## Workflow

1. Customer submits an enquiry through n8n.
2. FastAPI receives the enquiry.
3. LangGraph initiates the AI workflow.
4. Query Classifier identifies the enquiry category.
5. RAG retrieves relevant document passages.
6. Support Specialist generates a draft response.
7. Independent A2A specialist performs policy analysis.
8. Policy Reviewer evaluates the response.
9. Evidence validation checks citations and conflicts.
10. The response is validated or escalated.
11. The enquiry is stored in SQLite.
12. A human supervisor approves or rejects the response.
13. Approved responses are delivered through email.
14. Rejected responses are not emailed.

## Knowledge Base

The system uses the following demonstration documents:

| Document | Description |
|---|---|
| product_manual.pdf | Product instructions and troubleshooting |
| customer_faq.pdf | Frequently asked customer questions |
| refund_policy.pdf | Refund conditions and procedures |
| billing_policy.pdf | Payment and billing guidelines |

The documents intentionally contain conflicting refund periods to demonstrate policy conflict detection and human escalation.

## Project Structure

```text
Customer-Support-Multi-Agent-System/
├── agents/
├── a2a_service/
├── api/
├── database/
├── documents/
├── rag/
├── workflow/
├── tests/
├── n8n/
│   ├── customer_enquiry_workflow.json
│   └── human_approval_workflow.json
├── diagrams/
│   └── architecture.md
├── evidence/
│   └── test_results.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/SRUJAN-H-V/Customer-Support-Multi-Agent-System.git
cd Customer-Support-Multi-Agent-System
```

### 2. Create a virtual environment

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install Ollama models

Install Ollama and download the required models:

```powershell
ollama pull gemma3:4b
ollama pull nomic-embed-text
```

Verify the installed models:

```powershell
ollama list
```

### 5. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Configure the environment variables according to the local setup.

Example configuration:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
EMBEDDING_MODEL=nomic-embed-text
CHROMA_DB_PATH=./chroma_db
DOCUMENTS_PATH=./documents

A2A_HOST=127.0.0.1
A2A_PORT=8001

APP_HOST=127.0.0.1
APP_PORT=8000
DATABASE_PATH=./database/productcare.db
```

## Running the Application

Ensure Ollama is running before starting the application.

### Terminal 1 – A2A Specialist Server

```powershell
.venv\Scripts\Activate.ps1
python -X utf8 -m a2a_service.server
```

Agent Card:

http://127.0.0.1:8001/.well-known/agent-card.json

### Terminal 2 – FastAPI Backend

```powershell
.venv\Scripts\Activate.ps1
python -X utf8 -m api.main
```

API documentation:

http://127.0.0.1:8000/docs

Health endpoint:

http://127.0.0.1:8000/health

### Terminal 3 – n8n

Install Docker Desktop and start the n8n container.

For an existing container named n8n:

```powershell
docker start n8n
```

For a fresh n8n installation:

```powershell
docker volume create n8n_data

docker run -d --name n8n -p 127.0.0.1:5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
```

Open:

http://localhost:5678

Import both workflow JSON files from the n8n directory.

Configure the SMTP credentials separately using a valid email account.

The imported workflows use host.docker.internal to communicate with the FastAPI application running on the host machine.

## n8n Workflows

### Workflow 1 – Customer Enquiry Processing

- Receives customer enquiries through a webhook.
- Calls the FastAPI backend.
- Executes the LangGraph AI workflow.
- Returns the generated response and enquiry ID.
- Stores the enquiry for human approval.

Test webhook:

```text
POST /webhook-test/productcare-enquiry
```

### Workflow 2 – Human Approval and Email Delivery

- Receives the supervisor's decision.
- Records approval or rejection.
- Checks whether email delivery is permitted.
- Sends approved responses through SMTP.
- Records email delivery status.
- Prevents email delivery for rejected enquiries.
- Supports retrying failed email deliveries.

Test webhooks:

```text
POST /webhook-test/productcare-approval
POST /webhook-test/productcare-email-retry
```

Click Execute Workflow in n8n before calling a test webhook.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Application health check |
| POST | /enquiries | Process customer enquiry |
| GET | /enquiries | Retrieve stored enquiries |
| GET | /enquiries/pending | Retrieve pending enquiries |
| GET | /enquiries/{id} | Retrieve individual enquiry |
| POST | /enquiries/{id}/decision | Record supervisor decision |
| POST | /enquiries/{id}/email/claim | Claim eligible email delivery |
| POST | /enquiries/{id}/email/status | Update email status |

## Testing

Run the individual component tests from the project root.

### RAG Retrieval

```powershell
python -m tests.test_rag
```

### CrewAI Agents

```powershell
python -X utf8 -m tests.test_agents
```

### A2A Communication

```powershell
python -X utf8 -m tests.test_a2a
```

### LangGraph Workflow

```powershell
python -X utf8 -m tests.test_workflow
```

### Database Operations

```powershell
python -m tests.test_database
```

## Example Test Cases

| Customer Enquiry | Expected Behaviour |
|---|---|
| How can I get a copy of my invoice? | Validated response |
| How do I pair my Bluetooth headphones? | Evidence-based support response |
| What is the refund period? | Escalation due to conflicting policies |
| How do I repair my refrigerator? | Escalation due to insufficient evidence |
| A2A server unavailable | Safe escalation |
| Human supervisor approves | Email delivery permitted |
| Human supervisor rejects | Email not sent |
| SMTP delivery fails | Failure recorded and retry permitted |

Detailed test results are available in:

[Test Results](evidence/test_results.md)

## Human-in-the-Loop Approval

Every customer enquiry requires a supervisor decision before email delivery.

Approval states:

- PENDING
- APPROVED
- REJECTED

Email states:

- NOT_SENT
- SENDING
- SENT
- FAILED

The database enforces approval and delivery eligibility before an email can be sent.

## Error Handling

The application handles:

- Missing knowledge base evidence.
- Conflicting policy documents.
- Invalid document citations.
- Unavailable A2A services.
- Human rejection.
- SMTP failures.
- Duplicate approval attempts.
- Duplicate email delivery attempts.

## Security

- Environment variables are stored separately in the .env file.
- SMTP credentials are configured inside n8n.
- Local databases and generated files are excluded from Git.
- Sensitive credentials must not be committed to the repository.

## Limitations

- The system uses demonstration customer support documents.
- Local LLM performance depends on available hardware.
- LLM responses may occasionally contain inaccuracies.
- Citation validation does not guarantee complete semantic accuracy.
- Authentication and production-grade access control are not implemented.
- SMTP acceptance does not guarantee inbox placement.
- The application is intended for local academic demonstration.

## Future Enhancements

- Customer-facing web interface.
- Supervisor approval dashboard.
- Authentication and role-based access control.
- Integration with real customer support platforms.
- Production deployment and monitoring.

## Conclusion

ProductCare-AI demonstrates how multi-agent collaboration, RAG, A2A communication, workflow orchestration, deterministic validation, human approval, and automation can be combined to create a reliable customer support system.

## Academic Project

Developed as part of the Agentic AI coursework on Multi-Agent Systems with Retrieval-Augmented Generation.
