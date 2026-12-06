import os

from dotenv import load_dotenv
from crewai import LLM

load_dotenv()


def get_llm():
    return LLM(
        model=f"ollama_chat/{os.getenv('OLLAMA_MODEL', 'gemma3:4b')}",
        base_url=os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        ),
        temperature=0.1,
        timeout=180,
        max_tokens=768,
        context_window_size=4096
    )