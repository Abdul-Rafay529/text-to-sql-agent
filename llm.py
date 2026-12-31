"""Small wrapper so the model can be swapped. Default: a free local model through Ollama."""
import os

from openai import OpenAI


def ask(system: str, user: str) -> str:
    client = OpenAI(base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
                    api_key=os.getenv("LLM_API_KEY", "ollama"))
    reply = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "qwen2.5:7b"), temperature=0,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    return reply.choices[0].message.content or ""
