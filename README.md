# ProductCare AI

### Multi-Agent Product Support and Troubleshooting Assistant

ProductCare AI is an intelligent customer support application that diagnoses product issues, retrieves relevant knowledge from company documents, generates troubleshooting instructions, verifies policy compliance and escalates uncertain cases for human review.

## Features

- Multi-agent collaboration using CrewAI.
- Workflow orchestration using LangGraph.
- Structured product triage and troubleshooting reports.
- Retrieval-Augmented Generation (RAG) with document citations.
- Independent policy specialist using the A2A protocol.
- Warranty assessment and inspection recommendations.
- Detection and correction of unsupported replacement promises.
- Conflicting policy detection and escalation.
- Human approval before email delivery.
- Automated email delivery using n8n.
- Interactive Streamlit dashboard.
- Persistent SQLite and ChromaDB storage.
- Docker Compose deployment.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| Agent framework | CrewAI |
| Workflow orchestration | LangGraph |
| LLM provider | Groq |
| LLM model | openai/gpt-oss-120b |
| Embedding model | nomic-embed-text |
| Embedding provider | Ollama |
| Vector database | ChromaDB |
| Database | SQLite |
| Backend | FastAPI |
| Frontend | Streamlit |
| Agent communication | A2A |
| Automation | n8n |
| Deployment | Docker Compose |

## Agent Responsibilities

### 1. Triage Agent

Identifies the product, support category, issue type, severity, reported symptoms and warranty or replacement requests.

### 2. Troubleshooting Agent

Uses retrieved document evidence to generate structured diagnostic reports, troubleshooting steps, warranty assessments and customer response drafts.

### 3. Policy Reviewer

Reviews generated responses, identifies unsupported claims, checks policy compliance and recommends correction or escalation.

### 4. Independent A2A Policy Specialist

Operates as a separate service and independently evaluates the proposed response using the supplied document evidence.

## System Workflow

1. The customer submits an enquiry through Streamlit.
2. n8n forwards the enquiry to FastAPI.
3. LangGraph initiates the multi-agent workflow.
4. The Triage Agent identifies the issue.
5. RAG retrieves relevant knowledge from ChromaDB.
6. The Troubleshooting Agent generates a diagnostic report.
7. The independent A2A specialist performs policy analysis.
8. The Policy Reviewer evaluates the draft response.
9. Deterministic validation checks citations and unsupported commitments.
10. The workflow prepares a validated response or escalates the enquiry.
11. A human supervisor approves or rejects the prepared response.
12. Approved responses are delivered through n8n email automation.

## Knowledge Base

The application uses fictional company documents for academic demonstration.

- product_manual.pdf
- customer_faq.pdf
- refund_policy.pdf
- billing_policy.pdf
- warranty_policy.pdf
- troubleshooting_guide.pdf

Retrieved passages include document filenames and page references.

## Project Structure

```
Customer-Support-Multi-Agent-System/
├── agents/
├── a2a_service/
├── api/
├── database/
├── diagrams/
├── documents/
├── evidence/
├── n8n/
├── rag/
├── tests/
├── workflow/
├── app.py
├── productcare.css
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Installation and Deployment

### Prerequisites

- Git
- Docker Desktop with Docker Compose
- Ollama
- Groq API key
- Internet connection
- SMTP credentials for email delivery

### 1. Clone the repository

```bash
git clone https://github.com/SRUJAN-H-V/Customer-Support-Multi-Agent-System.git
cd Customer-Support-Multi-Agent-System
```

### 2. Configure environment variables

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure:

```ini
LLM_PROVIDER=groq
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Never commit actual API keys to the repository.

### 3. Prepare Ollama

Install and start Ollama.

Download the embedding model:

```bash
ollama pull nomic-embed-text
```

Ollama is used for document embeddings. Groq performs LLM inference.

### 4. Build the Docker image

```bash
docker compose config --quiet
docker compose build
```

### 5. Verify Ollama connectivity

```bash
docker compose run --rm --no-deps api curl -f http://host.docker.internal:11434/api/tags
```

### 6. Initialize the knowledge base

```bash
docker compose run --rm --no-deps api python -m rag.retriever
```

### 7. Start the application

```bash
docker compose up -d
docker compose ps
```

### 8. Configure n8n

Open http://localhost:5679 and create an owner account.

Import the following workflow files:

- n8n/customer_enquiry_workflow.json
- n8n/human_approval_workflow.json

Configure SMTP credentials in the Send Customer Email node.

For Gmail SMTP, use smtp.gmail.com, port 465, SSL/TLS and a valid Google App Password.

Publish both workflows.

### 9. Access the application

| Service | URL |
|---|---|
| ProductCare dashboard | http://localhost:8501 |
| FastAPI documentation | http://localhost:8000/docs |
| A2A Agent Card | http://localhost:8001/.well-known/agent-card.json |
| n8n | http://localhost:5679 |

## Example Demonstrations

### Normal troubleshooting

Customer enquiry:

> How do I pair my PC-100 wireless headphones with my phone?

The system retrieves relevant pairing instructions and prepares a response for supervisor approval.

### Unsupported replacement promise

Customer enquiry:

> My PC-100 headphones stopped working after I accidentally dropped them. Can I get a free replacement?

A controlled test injects an unsupported free replacement promise. The Policy Reviewer identifies the violation and corrects the response using warranty evidence.

### Conflicting policies

Customer enquiry:

> What is the refund period?

The system detects conflicting refund periods in the knowledge base and recommends supervisor review.

### Insufficient knowledge

Customer enquiry:

> How do I repair my refrigerator?

The system is designed to escalate unsupported product enquiries rather than invent a solution.

## Automated Testing

With the local Python environment and dependencies installed:

```bash
python -m tests.test_database
python -m tests.test_replacement_validation
```

For interactive workflow testing, start Ollama and the A2A service and configure the LLM provider:

```bash
python -m tests.test_workflow
```

The project includes tests for database operations, approval handling, replacement commitment detection and citation validation.

## Stopping the Application

```bash
docker compose down
```

Persistent Docker volumes preserve enquiries, embeddings and n8n configuration.

To restart the application:

```bash
docker compose up -d
```

## Security and Limitations

- API keys are stored in an ignored environment file.
- SMTP credentials are configured separately in n8n.
- Customer responses require human approval before delivery.
- Rule-based validation detects common unsupported replacement commitments but cannot detect every possible wording.
- AI-generated diagnostic reports require review.
- Groq inference requires internet connectivity and is subject to API limits.
- The application uses fictional product documentation and is intended for academic demonstration.
- The Docker services are exposed locally and are not intended for unrestricted public deployment.

## Conclusion

ProductCare AI demonstrates how multi-agent collaboration, retrieval-augmented generation, independent policy verification, human oversight and workflow automation can be combined into a deployable customer support and troubleshooting application.