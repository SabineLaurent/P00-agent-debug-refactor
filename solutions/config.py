"""Configuration centrale — variables d'environnement et constantes du projet."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY: str | None = os.getenv("ANTHROPIC_API_KEY")
MODEL_NAME: str = "claude-haiku-4-5"
KB_PATH: Path = Path(__file__).resolve().parent.parent / "data" / "kb.json"


def assert_config() -> None:
    """Vérifie au démarrage que la clé API est bien chargée."""
    if not ANTHROPIC_API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY manquante. Copier .env.example en .env "
            "et renseigner la clé fournie par le formateur."
        )
