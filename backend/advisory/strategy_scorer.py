"""
Strategy Scorer - Silent Scoring Phase (Step 2)

This module loads all trained ML models and scores strategies simultaneously
based on the feature dictionary from Step 1.

KEY BEHAVIOR:
- Loads all .joblib models once (at initialization)
- Each model expects certain features (trained on specific columns)
- Missing features automatically default to 0 (models handle this gracefully)
- Returns probability scores (0-1) for ALL strategies
- NO user interaction - completely silent
"""

import json
import joblib
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import warnings

warnings.filterwarnings('ignore')  # Suppress sklearn warnings about feature names

import os
print("CWD:", os.getcwd())

class StrategyScorer:
    """
    Loads ML models and scores all strategies based on feature dict.
    
    This is the "AI brain" that decides which strategies are promising
    without asking any additional questions yet.
    """
    
    def __init__(self, registry_file: str = None, models_dir: str = None):
        """
        Initialize scorer by loading all models.
        
        Args:
            registry_file: Path to strategy_registry.json
            models_dir: Directory containing .joblib model files (optional)
                       If None, paths in registry are resolved relative to registry file location
        """
        # Default paths
        if registry_file is None:
            registry_file = Path(__file__).parent / "strategy_registry.json"
        else:
            registry_file = Path(registry_file)
        
        self.registry_file = registry_file
        self.models_dir = Path(models_dir) if models_dir else None
        
        # Load strategy registry (metadata about all strategies)
        with open(registry_file, 'r') as f:
            config = json.load(f)
            self.strategies = config['strategies']
        
        # Load all ML models into memory
        # Structure: {strategy_id: model_object}
        self.models = self._load_all_models()
        
        print(f"✅ Loaded {len(self.models)} strategy models")
    
    def _load_all_models(self) -> Dict[str, any]:
        """
        Load all .joblib models from disk.
        
        WHY: Loading once at startup is faster than loading per-request.
        
        Models are expected to be saved as dictionaries with:
        - 'model': The actual XGBClassifier/sklearn model
        - 'features': List of feature names the model was trained on
        
        Returns:
            Dictionary mapping strategy_id -> model dict
        """
        models = {}
        
        for strategy in self.strategies:
            strategy_id = strategy['id']
            model_file_str = strategy['model_file']
            
            # Resolve model path
            if self.models_dir:
                # If models_dir is specified, use it as base
                model_file = self.models_dir / model_file_str
            else:
                # Otherwise, resolve relative to registry file location
                model_file = self.registry_file.parent / model_file_str
            
            try:
                # Load the trained model (sklearn, xgboost, etc.)
                print("Trying to load model from:", model_file)
                print("Absolute path:", os.path.abspath(model_file))
                print("Exists?", os.path.exists(model_file))
                model_dict = joblib.load(model_file)
                
                # Validate structure
                if isinstance(model_dict, dict) and 'model' in model_dict:
                    models[strategy_id] = model_dict
                    print(f"  ✓ Loaded: {strategy_id}")
                else:
                    # Backward compatibility: if not a dict, assume it's the model directly
                    models[strategy_id] = {'model': model_dict, 'features': None}
                    print(f"  ✓ Loaded: {strategy_id} (legacy format)")
                    
            except FileNotFoundError:
                print(f"  ⚠️  Model not found: {model_file} (skipping)")
            except Exception as e:
                print(f"  ⚠️  Error loading {strategy_id}: {e}")
        
        return models
    
    def score_all_strategies(self, features: Dict[str, int]) -> Dict[str, float]:
        """
        MAIN SCORING FUNCTION - Heart of Step 2
        
        Pass the same feature dict to ALL models and get probability scores.
        
        Args:
            features: Feature dictionary from Step 1 (base questions)
                     Example: {'has_equity_holdings': 1, 'parents_income_bracket': 0, ...}
        
        Returns:
            Dictionary mapping strategy_id -> probability (0.0 to 1.0)
            Example: {'ltcg_optimization': 0.74, 'parent_investment_routing': 0.52, ...}
        
        HOW IT WORKS:
        1. Convert feature dict to numpy array (models need array input)
        2. Handle missing features (model trained on 20 features, we only have 15)
        3. Call model.predict_proba() to get probability
        4. Return probabilities for all strategies
        """
        scores = {}
        
        for strategy_id, model in self.models.items():
            try:
                # Get probability that this strategy applies
                probability = self._score_single_strategy(model, features)
                scores[strategy_id] = probability
            except Exception as e:
                print(f"⚠️  Error scoring {strategy_id}: {e}")
                scores[strategy_id] = 0.0  # Default to 0 if scoring fails
        
        return scores
    
    def score_strategy(self, strategy_id: str, features: Dict[str, any]) -> float:
        """
        Score a SINGLE strategy with provided features.
        
        Used when we already know which strategies to score (e.g., after adaptive questions).
        
        Args:
            strategy_id: ID of strategy to score (e.g., 'ltcg_optimization')
            features: Feature dictionary with strategy-specific features
                     Example: {'has_equity_holdings': 1, 'last_12m_realized_ltcg': 50000, ...}
        
        Returns:
            Probability score (0.0 to 1.0)
        
        Raises:
            ValueError: If strategy_id doesn't exist or model not loaded
        """
        # Check if strategy exists
        if strategy_id not in self.models:
            available = list(self.models.keys())
            raise ValueError(f"Strategy '{strategy_id}' not found. Available: {available}")
        
        # Get model for this strategy
        model_dict = self.models[strategy_id]
        
        try:
            # Score using the same logic as score_all_strategies
            probability = self._score_single_strategy(model_dict, features)
            return probability
        except Exception as e:
            print(f"⚠️  Error scoring {strategy_id}: {e}")
            raise
    
    def _score_single_strategy(self, model_dict, features: Dict[str, int]) -> float:
        """
        Score a single strategy model.
        
        CRITICAL: Models expect specific features they were trained on.
        If a feature is missing from our dict, we default it to 0.
        
        Args:
            model_dict: Dictionary with 'model' and 'features' keys
            features: Current feature dictionary
        
        Returns:
            Probability (0.0 to 1.0)
        
        EXAMPLE:
        - Model was trained on: ['has_equity_holdings', 'tax_bracket', 'has_parents']
        - We provide: {'has_equity_holdings': 1, 'tax_bracket': 2, 'has_donations': 0}
        - Missing 'has_parents' -> defaults to 0
        - Array becomes: [1, 2, 0]
        """
        
        # Extract the actual model and features
        model = model_dict.get('model') if isinstance(model_dict, dict) else model_dict
        model_features = model_dict.get('features') if isinstance(model_dict, dict) else None
        
        # STEP 1: Get feature names model was trained on
        if model_features:
            # Use features stored with the model
            expected_features = model_features
        elif hasattr(model, 'feature_names_in_'):
            # Sklearn models store this after training
            expected_features = model.feature_names_in_
        elif hasattr(model, 'get_booster') and hasattr(model.get_booster(), 'feature_names'):
            # XGBoost models
            expected_features = model.get_booster().feature_names
        else:
            # Fallback: Use all features we have (risky, but works for demo)
            expected_features = list(features.keys())
        
        # STEP 2: Build feature array in correct order
        # If feature missing from our dict -> use 0
        feature_array = []
        for feature_name in expected_features:
            value = features.get(feature_name, 0)  # Default to 0 if missing
            feature_array.append(value)
        
        # STEP 3: Convert to numpy array (2D: [[val1, val2, ...]])
        # Models expect 2D array even for single prediction
        X = np.array([feature_array])
        
        # STEP 4: Get probability from model
        # predict_proba() returns [[prob_class_0, prob_class_1]]
        # We want prob_class_1 (probability strategy applies)
        proba = model.predict_proba(X)
        
        # Return probability of positive class (strategy applies)
        return float(proba[0][1])
    
    def rank_strategies(self, scores: Dict[str, float]) -> List[Tuple[str, float, Dict]]:
        """
        Rank strategies by probability score (high to low).
        
        Args:
            scores: Dictionary from score_all_strategies()
        
        Returns:
            List of tuples: (strategy_id, probability, strategy_metadata)
            Sorted by probability (highest first)
        
        Example output:
        [
            ('ltcg_optimization', 0.74, {'name': 'LTCG Tax Harvesting', ...}),
            ('parent_investment_routing', 0.52, {'name': 'Parent Investment...', ...}),
            ...
        ]
        """
        # Create list of (strategy_id, score, metadata) tuples
        ranked = []
        for strategy_id, score in scores.items():
            # Find strategy metadata
            metadata = next((s for s in self.strategies if s['id'] == strategy_id), {})
            ranked.append((strategy_id, score, metadata))
        
        # Sort by score (descending)
        ranked.sort(key=lambda x: x[1], reverse=True)
        
        return ranked
    
    def get_top_strategies(self, 
                          scores: Dict[str, float], 
                          threshold: float = 0.4, 
                          max_count: int = 3) -> List[str]:
        """
        Filter strategies worth pursuing.
        
        DECISION LOGIC:
        - Only return strategies above threshold (e.g., prob >= 0.4)
        - Limit to top N strategies (avoid overwhelming user)
        
        Args:
            scores: Scores from score_all_strategies()
            threshold: Minimum probability to consider (default 0.4 = 40%)
            max_count: Maximum strategies to return (default 3)
        
        Returns:
            List of strategy IDs to drill into
        
        WHY: This decides which strategies get follow-up questions in Step 4.
        Low-scoring strategies die here (good UX).
        """
        ranked = self.rank_strategies(scores)
        
        # Filter by threshold and limit count
        top_strategies = [
            strategy_id 
            for strategy_id, score, _ in ranked 
            if score >= threshold
        ][:max_count]
        
        return top_strategies


def print_scores(scores: Dict[str, float], strategies: List[Dict]):
    """
    Pretty print strategy scores.
    
    Args:
        scores: Score dictionary
        strategies: Strategy metadata list
    """
    print("\n" + "="*70)
    print("📊 STRATEGY SCORES (Silent ML Scoring Phase)")
    print("="*70)
    print(f"{'Strategy':<40} {'Probability':>12} {'Visual':>15}")
    print("-"*70)
    
    # Sort by score
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
    for strategy_id, score in sorted_scores:
        # Get strategy name
        metadata = next((s for s in strategies if s['id'] == strategy_id), {})
        name = metadata.get('name', strategy_id)
        
        # Visual bar
        bar_length = int(score * 20)
        bar = "█" * bar_length + "░" * (20 - bar_length)
        
        # Color coding
        if score >= 0.6:
            indicator = "🟢"
        elif score >= 0.4:
            indicator = "🟡"
        else:
            indicator = "🔴"
        
        print(f"{name:<40} {indicator} {score:>6.2%}  {bar}")
    
    print("="*70)


if __name__ == "__main__":
    """Demo: Load models and score dummy features"""
    
    print("\n🧪 TESTING STRATEGY SCORER (Step 2)\n")
    
    # Create dummy feature dict (from Step 1)
    dummy_features = {
        'has_equity_holdings': 1,
        'has_donations': 0,
        'has_adult_children': 0,
        'has_parents': 1,
        'parents_income_bracket': 0,  # Low income
        'is_married': 1,
        'spouse_has_income': 0,
        'owns_house': 1,
        'has_home_loan': 1,
        'is_senior_citizen': 0,
        'has_health_issues': 0,
        'has_business_income': 0,
        'has_rental_income': 0,
        'has_education_loan': 0,
        'gross_total_income': 1200000,
        'total_deductions': 150000,
        'taxable_income': 1050000,
        'tax_bracket': 2  # 10L+ bracket
    }
    
    print("Input features:")
    for k, v in dummy_features.items():
        print(f"  {k}: {v}")
    
    # Initialize scorer (loads all models)
    scorer = StrategyScorer()
    
    # Score all strategies (SILENT - no user interaction)
    scores = scorer.score_all_strategies(dummy_features)
    
    # Print results
    print_scores(scores, scorer.strategies)
    
    # Get top strategies
    top_strategies = scorer.get_top_strategies(scores, threshold=0.4, max_count=2)
    
    print("\n" + "="*70)
    print("🎯 TOP STRATEGIES TO PURSUE")
    print("="*70)
    print("(These will get follow-up questions in Step 4)\n")
    
    for strategy_id in top_strategies:
        score = scores[strategy_id]
        metadata = next((s for s in scorer.strategies if s['id'] == strategy_id), {})
        print(f"  • {metadata['name']}")
        print(f"    Probability: {score:.1%}")
        print(f"    {metadata['description']}\n")
    
    print("="*70)
    print("✅ Step 2 complete - Ready for Step 3 (adaptive questioning)")
