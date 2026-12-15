
import os

from dotenv import load_dotenv
from crewai import LLM

load_dotenv()


def get_llm():

    provider = os.getenv(
        "LLM_PROVIDER", "groq"
    ).lower()

    if provider == "groq":

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY is missing from .env"
            )

        return LLM(
            model=f"groq/{os.getenv('GROQ_MODEL', 'openai/gpt-oss-20b')}",
            api_key=api_key,
            temperature=0.1,
            timeout=120,
            max_tokens=4096
        )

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
