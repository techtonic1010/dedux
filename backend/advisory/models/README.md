# Strategy ML Models

This directory contains trained `.joblib` model files for each tax strategy.

## Expected Models

Place your trained models here with these exact filenames (as defined in `strategy_registry.json`):

- `ltcg_strategy.joblib` - LTCG tax harvesting strategy
- `parent_routing_strategy.joblib` - Parent investment routing
- `donation_strategy.joblib` - 80G donation optimization
- `huf_strategy.joblib` - HUF creation strategy
- `spouse_split_strategy.joblib` - Spouse income splitting
- `senior_parent_insurance_strategy.joblib` - Senior parent insurance 80D

## Model Requirements

Each model should:
1. Be a trained sklearn classifier (LogisticRegression, RandomForest, XGBoost, etc.)
2. Have `predict_proba()` method
3. Return probabilities for binary classification (not applicable / applicable)
4. Store feature names via `feature_names_in_` attribute

## How Models Are Used

```python
# Scorer loads all models at startup
scorer = StrategyScorer()

# Pass feature dict to ALL models
scores = scorer.score_all_strategies(features)
# Returns: {'ltcg_optimization': 0.74, 'parent_investment_routing': 0.52, ...}

# Missing features automatically default to 0
# Example: Model trained on 20 features, we provide 15 -> 5 will be 0
```

## Feature Handling

Models are robust to missing features:
- Each model was trained on specific features (varies by strategy)
- At scoring time, if a feature is missing from input dict -> defaults to 0
- Order is preserved based on `feature_names_in_` from training

Example:
```
Model expects: ['has_equity_holdings', 'tax_bracket', 'has_parents']
Input provides: {'has_equity_holdings': 1, 'tax_bracket': 2}
Scorer builds: [1, 2, 0]  <- 'has_parents' defaults to 0
```

## Placeholder Models

For testing without real models, you can create dummy models:

```python
from sklearn.linear_model import LogisticRegression
import joblib
import numpy as np

# Create dummy data
X = np.random.rand(100, 5)
y = np.random.randint(0, 2, 100)

# Train dummy model
model = LogisticRegression()
model.fit(X, y)

# Save
joblib.dump(model, 'ltcg_strategy.joblib')
```
