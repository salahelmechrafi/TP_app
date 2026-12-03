"""Configuration du projet : chemins et paramètres, lus depuis l'environnement."""
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Charge un fichier .env local sans écraser les variables déjà exportées."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


load_dotenv()

# Contrat d'entrée du modèle : noms et ordre des variables
FEATURES = ["temperature_c", "vibration_mm_s", "load_pct", "runtime_hours"]
TARGET = "failure"
SEED = 42


@dataclass(frozen=True)
class Settings:
    data_path: Path
    models_dir: Path
    threshold: float
    api_key: str | None = None
    cors_origins: tuple[str, ...] = ()
    log_dir: Path = ROOT / "logs"

    @property
    def model_path(self) -> Path:
        return self.models_dir / "model.joblib"

    @property
    def info_path(self) -> Path:
        return self.models_dir / "model_info.json"

    @property
    def metrics_path(self) -> Path:
        return self.models_dir / "metrics.json"

    @property
    def predictions_log(self) -> Path:
        return self.log_dir / "predictions.jsonl"


def get_settings() -> Settings:
    """Lit la configuration à chaque appel, pour que les tests puissent la modifier."""
    return Settings(
        data_path=Path(os.getenv("MAINTAI_DATA_PATH", str(ROOT / "data" / "sensors.csv"))),
        models_dir=Path(os.getenv("MAINTAI_MODELS_DIR", str(ROOT / "models"))),
        threshold=float(os.getenv("MAINTAI_THRESHOLD", "0.3")),
        api_key=os.getenv("MAINTAI_API_KEY") or None,
        cors_origins=tuple(
            o.strip()
            for o in os.getenv(
                "MAINTAI_CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
            ).split(",")
            if o.strip()
        ),
        log_dir=Path(os.getenv("MAINTAI_LOG_DIR", str(ROOT / "logs"))),
    )
