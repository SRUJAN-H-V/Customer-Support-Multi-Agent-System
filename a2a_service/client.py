import json
import os
import uuid

import httpx
from dotenv import load_dotenv

load_dotenv()


def get_server_url():

    host = os.getenv("A2A_HOST", "127.0.0.1")
    port = os.getenv("A2A_PORT", "8001")

    return f"http://{host}:{port}"


def discover_agent():

    response = httpx.get(
        get_server_url() + "/.well-known/agent-card.json",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def request_policy_analysis(
    query,
    category,
    evidence,
    draft
):

    agent_card = discover_agent()

    payload = {
        "query": query,
        "category": category,
        "evidence": evidence,
        "draft": draft
    }

    request_id = str(uuid.uuid4())

    request = {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "message/send",
        "params": {
            "message": {
                "kind": "message",
                "messageId": str(uuid.uuid4()),
                "role": "user",
                "parts": [
                    {
                        "kind": "text",
                        "text": json.dumps(payload)
                    }
                ]
            }
        }
    }

    response = httpx.post(
        agent_card["url"],
        json=request,
        timeout=210
    )

    response.raise_for_status()

    data = response.json()

    if "error" in data:
        raise RuntimeError(data["error"])

    if data.get("id") != request_id:
        raise RuntimeError("A2A response ID mismatch.")

    result = data["result"]

    if result.get("kind") != "message":
        raise ValueError("Unexpected A2A response type.")

    text = "\n".join(
        part["text"]
        for part in result.get("parts", [])
        if part.get("kind") == "text"
    )

    analysis = json.loads(text)

    if analysis.get("status") not in [
        "PASS", "ESCALATE"
    ]:
        raise ValueError("Invalid A2A decision.")

    analysis["agent_name"] = agent_card["name"]
    analysis["request_id"] = request_id
    analysis["protocol"] = "A2A JSON-RPC"

    return analysis