from pathlib import Path
from typing import Any

MODEL_PATH = Path(__file__).parent / "saved_model" / "ckd_model.joblib"


def predict(features: dict[str, Any]) -> dict[str, Any]:
    """Return a prediction only when the project team has supplied a trained model."""
    if not MODEL_PATH.exists():
        return {
            "model_status": "not_integrated",
            "prediction": None,
            "message": "A validated trained model has not been added yet.",
        }

    raise NotImplementedError("Load the evaluated model and dataset-specific preprocessing here.")
