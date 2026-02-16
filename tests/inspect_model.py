#!/usr/bin/env python3
"""
Inspect the structure of the XGBoost models
"""

import joblib
import sys

# Load one model to inspect
model_path = "backend/extraction/models/xgb_ltcg_model.joblib"

print("=" * 70)
print(f"INSPECTING MODEL: {model_path}")
print("=" * 70)
print()

model = joblib.load(model_path)

print(f"Model type: {type(model)}")
print()

if isinstance(model, dict):
    print("Model is a dictionary with keys:")
    for key in model.keys():
        value = model[key]
        print(f"  '{key}': {type(value).__name__}")
        
        if key == 'model':
            print(f"    -> Model class: {type(value)}")
            print(f"    -> Has predict_proba: {hasattr(value, 'predict_proba')}")
            print(f"    -> Has predict: {hasattr(value, 'predict')}")
        elif key == 'feature_names':
            print(f"    -> Features ({len(value)}): {value}")
print()
