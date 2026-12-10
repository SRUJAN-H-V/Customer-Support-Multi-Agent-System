import os

import uvicorn
from dotenv import load_dotenv

from a2a.server.apps import A2AStarletteApplication

from a2a.server.request_handlers import (
    DefaultRequestHandler
)

from a2a.server.tasks import InMemoryTaskStore

from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentSkill
)

from a2a_service.executor import PolicyAgentExecutor

load_dotenv()

HOST = os.getenv("A2A_HOST", "127.0.0.1")
PORT = int(os.getenv("A2A_PORT", "8001"))


skill = AgentSkill(
    id="policy_analysis",
    name="Customer Policy Analysis",
    description=(
        "Analyzes customer support policies, "
        "detects conflicts and recommends escalation."
    ),
    tags=[
        "customer-support",
        "policy",
        "refund",
        "compliance"
    ],
    examples=[
        "Identify conflicting refund policies.",
        "Check whether a customer response "
        "is supported by document evidence."
    ]
)


agent_card = AgentCard(
    name="ProductCare Policy Specialist",
    description=(
        "Independent A2A agent for customer "
        "support policy verification."
    ),
    url=f"http://{HOST}:{PORT}/",
    version="1.0.0",
    default_input_modes=["text"],
    default_output_modes=["text"],
    capabilities=AgentCapabilities(
        streaming=False
    ),
    skills=[skill]
)


request_handler = DefaultRequestHandler(
    agent_executor=PolicyAgentExecutor(),
    task_store=InMemoryTaskStore()
)


server = A2AStarletteApplication(
    agent_card=agent_card,
    http_handler=request_handler
)

app = server.build()


if __name__ == "__main__":

    print("=" * 60)
    print("ProductCare-AI - A2A Policy Specialist")
    print(f"Server: http://{HOST}:{PORT}")
    print("=" * 60)

    uvicorn.run(
        app,
        host=HOST,
        port=PORT
    )