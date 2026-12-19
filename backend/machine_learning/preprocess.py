from typing import Any


FEATURE_NAMES = [
    "age", "bp", "sg", "al", "su", "rbc", "pc", "pcc", "ba", "bgr",
    "bu", "sc", "sod", "pot", "hemo", "pcv", "wc", "rc", "htn", "dm",
    "cad", "appet", "pe", "ane",
]


def prepare_features(data: dict[str, Any]) -> list[Any]:
    """Keep the Kaggle feature order in one place for the eventual trained model."""
    return [data.get(feature_name) for feature_name in FEATURE_NAMES]
