# ai_engine/__init__.py
# Makes ai_engine a Python package

from .ids_model import IDSModel
from .malware_model import MalwareModel
from .prediction_model import PredictionModel
from .explainability import explain_prediction

__all__ = [
    "IDSModel",
    "MalwareModel", 
    "PredictionModel",
    "explain_prediction"
]

print("✅ AI Engine loaded successfully")