"""Configuration centrale — variables d'environnement et constantes du projet."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

AZURE_AI_INFERENCE_ENDPOINT: str | None = os.getenv("AZURE_AI_INFERENCE_ENDPOINT")
AZURE_AI_INFERENCE_API_KEY: str | None = os.getenv("AZURE_AI_INFERENCE_API_KEY")
AZURE_AI_INFERENCE_MODEL: str = os.getenv("AZURE_AI_INFERENCE_MODEL", "Kimi-K2.6")

KB_PATH: Path = Path(__file__).resolve().parent.parent / "data" / "kb.json"


def assert_config() -> None:
    """Vérifie au démarrage que l'endpoint et la clé Azure sont bien chargés."""
    missing = [
        name
        for name, value in [
            ("AZURE_AI_INFERENCE_ENDPOINT", AZURE_AI_INFERENCE_ENDPOINT),
            ("AZURE_AI_INFERENCE_API_KEY", AZURE_AI_INFERENCE_API_KEY),
        ]
        if not value
    ]
    if missing:
        raise RuntimeError(
            f"Variables manquantes : {', '.join(missing)}. "
            "Copier .env.example en .env et renseigner les valeurs fournies par le formateur."
        )
