
# ProductCare-AI System Architecture

```mermaid
flowchart TD
    A[Customer Enquiry] --> B[n8n Enquiry Webhook]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Workflow]

    subgraph AI[Multi-Agent AI System]
        D --> E[Query Classifier - CrewAI]
        E --> F[RAG Retrieval]
        F --> G[Support Specialist - CrewAI]
        G --> H[A2A Client]
        H --> I[Policy Reviewer - CrewAI]
        I --> J[Evidence Validation]
        J --> K{Validation Decision}
        K -->|PASS| L[Validated Response]
        K -->|ESCALATE| M[Safe Escalation]
        L --> N[Pending Human Approval]
        M --> N
    end

    F <--> O[(ChromaDB)]
    P[PDF Knowledge Base] --> Q[Ollama Embeddings]
    Q --> O

    H <-->|A2A JSON-RPC| R[Independent Policy Specialist]

    E -.-> S[Ollama Gemma3:4b]
    G -.-> S
    I -.-> S
    R -.-> S

    N --> T[(SQLite Database)]
    T --> U[Human Supervisor]

    U --> V[n8n Approval Webhook]
    V --> W[Record Human Decision]
    W --> X{Approved?}

    X -->|No| Y[Reject - No Email]
    X -->|Yes| Z[Claim Email Delivery]
    Z --> AA[SMTP Send Email]

    AA -->|Success| AB[Record SENT]
    AA -->|Failure| AC[Record FAILED]

    AC --> AD[Retry Email Webhook]
    AD --> Z

    AB --> AE[Customer Email Inbox]
```
