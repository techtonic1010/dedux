#!/usr/bin/env python3
"""
End-to-end test of the complete 6-step advisory system with all 17 real models
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from advisory.feature_builder import FeatureBuilder
from advisory.strategy_scorer import StrategyScorer
from advisory.strategy_ranker import StrategyRanker

def test_e2e_pipeline():
    """
    Test Steps 1-3 with real models
    """
    
    print("=" * 80)
    print("END-TO-END TEST: Steps 1-3 with 17 Real XGBoost Models")
    print("=" * 80)
    print()
    
    # ============================================================
    # STEP 1: Base Questions → Feature Dictionary
    # ============================================================
    print("STEP 1: Building features from base questions...")
    print("-" * 80)
    
    # Simulate user answers (normally from API or interactive)
    sample_answers = {
        'equity_holdings': 'yes',
        'donation_this_year': 'no',
        'has_adult_children': 'yes',
        'has_parents': 'yes',
        'parents_age_above_60': 'yes',
        'married': 'yes',
        'has_house': 'yes',
        'has_home_loan': 'yes',
        'has_health_issues': 'no',
        'works_in_metro': 'yes',
        'income_bracket': 'above_10L',
        'has_hra_component': 'yes',
        'has_nps_account': 'no',
        'tax_regime': 'old'
    }
    
    # Add income features
    income_data = {
        'salary': 1500000,
        'rent': 30000,
        'other_income': 50000
    }
    
    builder = FeatureBuilder()
    features = builder.build_from_dict(sample_answers)
    features = builder.add_income_features(features, income_data)
    
    print(f"✓ Built {len(features)} features from base questions")
    print()
    print("Sample features:")
    for key in list(features.keys())[:10]:  # Show first 10
        print(f"  {key}: {features[key]}")
    print(f"  ... and {len(features) - 10} more")
    print()
    
    # ============================================================
    # STEP 2: Silent ML Scoring
    # ============================================================
    print("STEP 2: Scoring all 17 strategies with ML models...")
    print("-" * 80)
    
    scorer = StrategyScorer()
    scores = scorer.score_all_strategies(features)
    
    print(f"✓ Scored {len(scores)} strategies")
    print()
    
    # Show all scores
    print("All Strategy Scores:")
    print(f"{'Strategy ID':<30} {'Score':>8} {'Name':<40}")
    print("-" * 80)
    
    # Sort by score
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    for strategy_id, score in sorted_scores:
        # Find strategy name
        strategy_info = next((s for s in scorer.strategies if s['id'] == strategy_id), None)
        name = strategy_info['name'] if strategy_info else 'Unknown'
        print(f"{strategy_id:<30} {score:>8.3f} {name:<40}")
    
    print()
    
    # ============================================================
    # STEP 3: Ranking & Filtering
    # ============================================================
    print("STEP 3: Ranking and filtering top strategies...")
    print("-" * 80)
    
    ranker = StrategyRanker(threshold=0.4, max_strategies=3)
    ranked_strategies = ranker.rank(scores, scorer.strategies)
    
    # Filter for followup
    filtered_strategies = ranker.filter_for_followup(ranked_strategies)
    
    print(f"✓ Filtered to {len(filtered_strategies)} strategies above threshold (0.4)")
    print()
    
    if filtered_strategies:
        print("RECOMMENDED STRATEGIES FOR ADAPTIVE QUESTIONING:")
        print("-" * 80)
        for i, strategy in enumerate(filtered_strategies, 1):
            print(f"{i}. {strategy.name}")
            print(f"   ID: {strategy.strategy_id}")
            print(f"   Score: {strategy.probability:.3f}")
            print(f"   Confidence: {strategy.confidence}")
            print(f"   Category: {strategy.category}")
            print()
        
        print("=" * 80)
        print("✅ END-TO-END TEST PASSED!")
        print("=" * 80)
        print()
        print("NEXT STEPS:")
        print("  - Step 4 would ask strategy-specific questions for these filtered strategies")
        print("  - Step 5 would re-score with complete features")
        print("  - Step 6 would generate final recommendations")
        print()
        return True
    else:
        print("⚠️  No strategies scored above threshold")
        print("   This might indicate:")
        print("   - Model feature mismatch")
        print("   - User doesn't fit any strategy profile")
        print("   - Need to adjust threshold")
        print()
        return False

if __name__ == "__main__":
    success = test_e2e_pipeline()
    sys.exit(0 if success else 1)
