#!/usr/bin/env python3
"""
Test script for Step 2: Silent Strategy Scoring

This demonstrates how the ML models score all strategies simultaneously
without any user interaction.

Run: python3 test_strategy_scoring.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from advisory.feature_builder import FeatureBuilder
from advisory.strategy_scorer import StrategyScorer, print_scores


def create_dummy_models():
    """
    Create dummy .joblib models for testing.
    
    WHY: You don't have real trained models yet, so we create
    dummy models that just return random probabilities.
    
    In production, replace these with your actual trained models.
    """
    from sklearn.linear_model import LogisticRegression
    import joblib
    import numpy as np
    
    models_dir = Path(__file__).parent / "backend" / "advisory" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # Model filenames from strategy_registry.json
    model_files = [
        "ltcg_strategy.joblib",
        "parent_routing_strategy.joblib",
        "donation_strategy.joblib",
        "huf_strategy.joblib",
        "spouse_split_strategy.joblib",
        "senior_parent_insurance_strategy.joblib"
    ]
    
    print("📦 Creating dummy models for testing...")
    
    for model_file in model_files:
        model_path = models_dir / model_file
        
        if model_path.exists():
            print(f"  ✓ {model_file} already exists")
            continue
        
        # Create dummy training data (random features)
        np.random.seed(42)
        X = np.random.rand(100, 18)  # 18 features (from base questions + income)
        y = np.random.randint(0, 2, 100)  # Binary: 0=not applicable, 1=applicable
        
        # Train a simple model
        model = LogisticRegression(random_state=42)
        model.fit(X, y)
        
        # Save model
        joblib.dump(model, model_path)
        print(f"  ✓ Created {model_file}")
    
    print("✅ Dummy models ready\n")


def test_full_pipeline():
    """
    Test complete pipeline: Base questions -> Feature dict -> ML scoring
    """
    print("\n" + "="*70)
    print("FULL PIPELINE TEST: Step 1 + Step 2")
    print("="*70)
    
    # STEP 1: Build feature dict (simulated answers)
    print("\n📋 STEP 1: Building feature dictionary from base questions...")
    
    answers = {
        "equity_holdings": True,
        "donations": False,
        "adult_children": False,
        "parents_exist": True,
        "parents_income": 0,  # Low income bracket
        "married": True,
        "spouse_income": False,
        "home_ownership": True,
        "home_loan": True,
        "senior_citizen": False,
        "health_issues": False,
        "business_income": False,
        "rental_income": False,
        "education_loan": False
    }
    
    builder = FeatureBuilder()
    features = builder.build_from_dict(answers)
    
    # Add income features
    mock_income = {
        "gross_total_income": 1200000,
        "total_deductions": 150000,
        "taxable_income": 1050000
    }
    features = builder.add_income_features(features, mock_income)
    
    print(f"✅ Built {len(features)} features")
    
    # STEP 2: Score all strategies (SILENT - no user interaction)
    print("\n🤖 STEP 2: Silent ML scoring of all strategies...")
    print("(Passing feature dict to all models simultaneously)\n")
    
    scorer = StrategyScorer()
    scores = scorer.score_all_strategies(features)
    
    # Display results
    print_scores(scores, scorer.strategies)
    
    # Get top strategies
    print("\n🎯 FILTERING TOP STRATEGIES...")
    print("(Only strategies with probability >= 40% and top 2)\n")
    
    top_strategies = scorer.get_top_strategies(scores, threshold=0.4, max_count=2)
    
    if top_strategies:
        print("Strategies selected for follow-up questions:")
        for strategy_id in top_strategies:
            score = scores[strategy_id]
            metadata = next((s for s in scorer.strategies if s['id'] == strategy_id), {})
            print(f"  ✓ {metadata['name']} ({score:.1%} probability)")
        
        print("\n" + "="*70)
        print("✅ STEP 2 COMPLETE")
        print("="*70)
        print("\nNext: Step 3 - Ask strategy-specific questions for these top strategies")
    else:
        print("⚠️  No strategies above threshold - user profile doesn't match any strategies")
        print("   (This is fine - not everyone needs advanced strategies)")


def explain_what_happened():
    """
    Explain what Step 2 does in detail
    """
    print("\n" + "="*70)
    print("💡 WHAT JUST HAPPENED (Step 2 Explanation)")
    print("="*70)
    print("""
1. FEATURE DICTIONARY (from Step 1)
   - 18 features collected from base questions + income data
   - Example: {'has_equity_holdings': 1, 'parents_income_bracket': 0, ...}

2. MODEL LOADING
   - StrategyScorer loaded 6 .joblib models (one per strategy)
   - Each model was trained to predict: "Does this strategy apply?"
   - Models stored in memory for fast scoring

3. SILENT SCORING
   - Same feature dict passed to ALL 6 models
   - Each model:
     a) Extracts only the features it was trained on
     b) Defaults missing features to 0
     c) Returns probability (0.0 to 1.0)
   
   Example:
   - LTCG model needs: ['has_equity_holdings', 'tax_bracket']
   - Parent routing model needs: ['has_parents', 'parents_income_bracket']
   - Both get the SAME feature dict, extract what they need

4. RANKING
   - All scores collected: {'ltcg': 0.74, 'parent_routing': 0.52, ...}
   - Sorted by probability (highest first)

5. FILTERING
   - Applied threshold (prob >= 0.4) and limit (top 2)
   - Only promising strategies move to Step 3
   - Low-scoring strategies eliminated (user never sees them)

6. USER EXPERIENCE
   - User answered 14 simple questions once
   - ML evaluated 6 complex strategies silently
   - User will only see 1-2 relevant strategies
   - No exhaustive form-filling!

KEY INSIGHT:
Models don't need all features. Missing features = 0. This is why we can
ask base questions ONCE and score ALL strategies simultaneously.
""")
    print("="*70)


if __name__ == "__main__":
    # Create dummy models first
    create_dummy_models()
    
    # Run full pipeline test
    test_full_pipeline()
    
    # Explain what happened
    explain_what_happened()
    
    print("\n🎉 Test complete! Check the scores and rankings above.")
    print("💡 With real trained models, scores would be more meaningful.")
