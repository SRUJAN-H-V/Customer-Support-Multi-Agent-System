from crewai import Agent, Task
from agents.llm import get_llm


def create_support_specialist():
    return Agent(
        role="Support Specialist",
        goal="Answer customer questions using only document evidence.",
        backstory="You provide concise and accurate customer support.",
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
        max_iter=2
    )


def create_support_task(agent, classification_task):
    return Task(
        description="""
Customer question:
{query}

Document evidence:
{evidence}

Rules:
- Answer the exact question asked.
- Use only directly relevant document information.
- Ignore unrelated information.
- Do not assume the customer has a problem unless stated.
- Do not add general knowledge or unsupported advice.
- Cite the exact PDF filename and page number.
- Keep the response under 150 words.
- Do not explain your reasoning or writing choices.
- If evidence is missing, state that supervisor review is required.
- If relevant policies conflict, report both conflicting claims.
- Never guarantee an unverified refund.

Return only the customer response draft.
        """,
        expected_output="A concise grounded answer with citations.",
        agent=agent,
        context=[classification_task]
    )