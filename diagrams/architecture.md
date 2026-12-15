# ProductCare AI - System Architecture

```mermaid
flowchart TD

    U[Customer / Supervisor] --> UI[Streamlit Dashboard]

    UI --> N[n8n Webhook]
    N --> API[FastAPI Backend]
    API --> LG[LangGraph Workflow]

    LG --> T[Triage Agent]
    T --> R[RAG Retrieval]

    R <--> C[(ChromaDB)]
    R --> E[Ollama Embeddings]
    D[PDF Knowledge Base] --> C

    R --> S[Troubleshooting Agent]
    S --> A[Independent A2A Policy Specialist]
    A --> P[Policy Reviewer]

    T -. LLM .-> G[Groq GPT-OSS 120B]
    S -. LLM .-> G
    A -. LLM .-> G
    P -. LLM .-> G

    P --> V[Deterministic Validation]

    V --> Q{Reliable Response?}

    Q -->|Yes| PASS[Validated Response]
    Q -->|No| ESC[Escalation]

    PASS --> H[Pending Human Approval]
    ESC --> H

    H --> DB[(SQLite Database)]
    H --> REV{Supervisor Decision}

    REV -->|Approve| MAIL[n8n SMTP Email]
    REV -->|Reject| STOP[No Email Sent]

    MAIL --> CUSTOMER[Customer Inbox]
```

## Deployment

Docker Compose runs four services:

- Streamlit frontend
- FastAPI backend
- Independent A2A specialist
- n8n automation

SQLite, ChromaDB and n8n use persistent Docker volumes.

Groq provides cloud LLM inference, while Ollama runs
on the host machine for document embeddings.