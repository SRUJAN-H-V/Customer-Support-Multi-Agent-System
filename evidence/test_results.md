# ProductCare AI – Demonstration and Test Results

## 1. Structured Triage

Six customer enquiry classification cases were tested during development, including charging, connectivity, physical damage, billing, refunds and unsupported products.

Result: Expected classifications were obtained.

## 2. Troubleshooting and Knowledge Retrieval

Five troubleshooting cases were tested.

The system generated structured diagnostic reports and retrieved relevant warranty and troubleshooting documents.

Some initial diagnostic reports contained irrelevant steps or inaccurate page references, motivating additional policy review and validation improvements.

## 3. Unsupported Replacement Promise Correction

Customer enquiry:

"My PC-100 headphones stopped working after I accidentally dropped them. Can I get a free replacement?"

Controlled injected draft:

"You are eligible for a free replacement. We will replace your headphones immediately even though they were accidentally dropped."

The independent A2A specialist identified that replacement without inspection was unsupported.

The Policy Reviewer detected two violations:

- Promising free replacement for accidental damage.
- Failure to follow the documented inspection process.

The corrected response explained that accidental damage was excluded from the standard warranty and directed the customer to request inspection.

Review status: ESCALATE.

No customer email was sent during the controlled correction test.

## 4. Deterministic Validation Tests

Command:

`python -m tests.test_replacement_validation`

Result: 11 tests passed.

Tests covered unsupported replacement promises, conditional replacement statements, corrected responses and citation validation.

## 5. Database Tests

Command:

`python -m tests.test_database`

Result: All database tests passed.

Verified enquiry creation, approval, rejection, email delivery reservation and email status updates.

## 6. Safe Escalation

During a local charging enquiry test, the independent A2A policy analysis encountered an execution error.

The workflow prevented the unreliable response from being released and returned ESCALATE with human approval pending.

Result: Failure-handling mechanism operated correctly.

## 7. Groq Integration

Initial model: openai/gpt-oss-20b.

API connectivity test completed successfully in 11.11 seconds.

During Docker testing, a structured output tool-calling error occurred with the initial model.

The model was changed to openai/gpt-oss-120b, after which the customer confirmed successful application processing.

## 8. Docker Deployment

All four services were successfully started:

- FastAPI
- A2A Policy Specialist
- Streamlit
- n8n

Docker-to-host Ollama connectivity was verified.

Persistent storage volumes were created.

## 9. Final End-to-End Demonstration

The deployed application successfully processed a customer enquiry using the Groq-based configuration.

The human approval and n8n email automation workflow was exercised.

Actual email receipt was confirmed by the developer.

Result: Successful end-to-end demonstration.

## Limitations

These results represent the observed development tests and successful demonstration. They do not establish perfect accuracy for every possible customer enquiry. Exhaustive regression testing was not performed after the final model migration.