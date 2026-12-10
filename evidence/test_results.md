# ProductCare-AI – Test Results

## Functional Testing

| Test Case | Expected Result | Observed Result |
|---|---|---|
| RAG document retrieval | Relevant PDF passages with citations | Passed |
| CrewAI agent execution | Three collaborating agents | Passed |
| Refund policy conflict | ESCALATE | Passed |
| Bluetooth pairing | Valid instructions with citations | Passed in earlier test |
| Invoice request | PASS | Passed |
| Unsupported refrigerator repair | ESCALATE | Passed |
| Invalid PDF citation | ESCALATE | Passed |
| A2A agent discovery | Agent Card returned | Passed |
| A2A communication | Structured JSON-RPC response | Passed |
| A2A server unavailable | Safe escalation | Passed |
| FastAPI enquiry submission | Enquiry stored in SQLite | Passed |
| n8n enquiry processing | AI workflow triggered | Passed |
| Human approval | APPROVED | Passed |
| Email sending failure | FAILED recorded | Passed |
| Email retry | SENT | Passed |
| Actual email receipt | Message received | Passed – received in Spam |
| Human rejection | REJECTED | Passed |
| Email prevention after rejection | NOT_SENT | Passed |

## A2A Failure Handling

When the independent Policy Specialist server was stopped, the A2A client detected a connection refusal.

Although the Policy Reviewer returned PASS, the evidence validation node enforced escalation.

Final Status: ESCALATE

Human Approval: PENDING

## Human Rejection Test

Enquiry ID: 30d294d6-7cb3-4ffe-bd20-3495523745c7

AI Status: ESCALATE

Approval Status: REJECTED

Email Status: NOT_SENT

Result: The system successfully prevented email delivery following human rejection.

## Known Limitations

- Local LLM responses may occasionally contain inaccurate information or invalid citations.
- Citation validation does not guarantee complete semantic accuracy.
- Supervisor authentication is not implemented.
- The application is intended for a local academic demonstration.
- SMTP acceptance does not guarantee inbox placement.

## Conclusion

The system demonstrated multi-agent collaboration, retrieval-augmented generation, independent A2A communication, conditional routing, conflict escalation, human approval, automated email delivery and failure recovery.