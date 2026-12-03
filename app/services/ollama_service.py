import httpx
from typing import Any

from app.config.settings import OLLAMA_BASE_URL

MODELS = {
    "fast": "llama3.2:3b",
    "advanced": "qwen2.5:7b",
    "embedding": "nomic-embed-text:latest"
}


async def check_ollama() -> dict[str, Any]:

    async with httpx.AsyncClient(timeout=30) as client:

        response = await client.get(
            f"{OLLAMA_BASE_URL}/api/tags"
        )

        response.raise_for_status()

        data = response.json()

        installed = [
            model["name"]
            for model in data.get("models", [])
        ]

        return {
            "status": "connected",
            "installed_models": installed
        }


async def generate_response(
    prompt: str,
    model_type: str = "fast"
) -> dict[str, Any]:

    model = MODELS.get(model_type)

    if not model:
        raise ValueError("Invalid model type")

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    async with httpx.AsyncClient(timeout=180) as client:

        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json=payload
        )

        response.raise_for_status()

        result = response.json()

        return {
            "model": model,
            "response": result.get("response", "")
        }


async def generate_embedding(text: str) -> list[float]:

    payload = {
        "model": MODELS["embedding"],
        "input": text
    }

    async with httpx.AsyncClient(timeout=60) as client:

        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/embed",
            json=payload
        )

        response.raise_for_status()

        result = response.json()

        return result["embeddings"][0]
