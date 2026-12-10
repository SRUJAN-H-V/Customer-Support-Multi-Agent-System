import asyncio
import json

from a2a.server.agent_execution import (
    AgentExecutor,
    RequestContext
)

from a2a.server.events import EventQueue

from a2a.utils import new_agent_text_message

from a2a_service.policy_agent import PolicySpecialist


class PolicyAgentExecutor(AgentExecutor):

    def __init__(self):
        self.agent = PolicySpecialist()

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):

        print("[A2A Server] Policy analysis requested")

        try:

            payload = json.loads(
                context.get_user_input()
            )

            result = await asyncio.to_thread(
                self.agent.analyze,
                payload["query"],
                payload["category"],
                payload["evidence"],
                payload["draft"]
            )

            print(
                "[A2A Server] Decision:",
                result["status"]
            )

        except Exception as error:

            print("[A2A Server] Error:", error)

            result = {
                "status": "ESCALATE",
                "reason": "Policy specialist execution failed.",
                "conflicts": [],
                "violations": [],
                "recommendation": "Manual supervisor review required.",
                "citations": [],
                "error": True
            }

        await event_queue.enqueue_event(
            new_agent_text_message(
                json.dumps(
                    result,
                    ensure_ascii=False
                )
            )
        )

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):

        raise NotImplementedError(
            "Task cancellation is not supported."
        )