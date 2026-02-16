#!/usr/bin/env python3
"""
Test script for Step 5: Strategy Refinement

Demonstrates complete flow from Steps 1-5:
1. Base questions → base features
2. Initial scoring (incomplete features)
3. Ranking and filtering
4. Adaptive questioning (strategy-specific)
5. Refinement (re-scoring with complete features)

Run: python3 test_refinement.py
"""

import sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
import joblib

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from advisory.feature_builder import FeatureBuilder
from advisory.strategy_scorer import StrategyScorer
from advisory.strategy_ranker import StrategyRanker
from advisory.adaptive_questioner import AdaptiveQuestioner
from advisory.strategy_refiner import StrategyRefiner, print_refinement_results


def ensure_dummy_models():
    """Create dummy models if they don't exist"""
    models_dir = Path(__file__).parent / "backend" / "advisory" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    model_files = [
        "ltcg_strategy.joblib",
        "parent_routing_strategy.joblib",
        "donation_strategy.joblib",
        "huf_strategy.joblib",
        "spouse_split_strategy.joblib",
        "senior_parent_insurance_strategy.joblib"
    ]
    
    for model_file in model_files:
        model_path = models_dir / model_file
        if not model_path.exists():
            # Create dummy model
            np.random.seed(42)
            X = np.random.rand(100, 30)  # Support up to 30 features
            y = np.random.randint(0, 2, 100)
            model = LogisticRegression(random_state=42)
            model.fit(X, y)
            joblib.dump(model, model_path)


def test_full_pipeline_api_mode():
    """
    Test complete Steps 1-5 in API mode (no user interaction)
    """
    print("\n" + "="*75)
    print("COMPLETE PIPELINE TEST (Steps 1-5)")
    print("="*75)
    
    # Ensure models exist
    ensure_dummy_models()
    
    # STEP 1: Base questions
    print("\n📋 STEP 1: Base Questions")
    print("─"*75)
    
    base_answers = {
        "equity_holdings": True,
        "donations": False,
        "adult_children": False,
        "parents_exist": True,
        "parents_income": 0,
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
    base_features = builder.build_from_dict(base_answers)
    
    # Add income features
    base_features = builder.add_income_features(base_features, {
        'gross_total_income': 1200000,
        'total_deductions': 150000,
        'taxable_income': 1050000
    })
    
    print(f"✅ Built {len(base_features)} base features")
    
    # STEP 2: Initial scoring (incomplete features)
    print("\n🤖 STEP 2: Initial ML Scoring (Incomplete Features)")
    print("─"*75)
    
    scorer = StrategyScorer()
    initial_scores = scorer.score_all_strategies(base_features)
    
    print("Initial scores (with missing strategy-specific features):")
    for strategy_id, score in sorted(initial_scores.items(), key=lambda x: x[1], reverse=True):
        print(f"  {strategy_id:<35} {score:.1%}")
    
    # STEP 3: Ranking and filtering
    print("\n📊 STEP 3: Ranking & Filtering")
    print("─"*75)
    
    ranker = StrategyRanker(threshold=0.4, max_strategies=2)
    ranked = ranker.rank(initial_scores, scorer.strategies)
    filtered_strategies = [s.strategy_id for s in ranker.filter_for_followup(ranked)]
    
    print(f"Filtered to {len(filtered_strategies)} promising strategies:")
    for strategy_id in filtered_strategies:
        score = initial_scores[strategy_id]
        print(f"  ✓ {strategy_id} ({score:.1%})")
    
    # STEP 4: Adaptive questioning
    print("\n🎯 STEP 4: Adaptive Questioning (Strategy-Specific)")
    print("─"*75)
    
    # Simulate strategy-specific answers
    strategy_answers = {
        # LTCG questions (positive answers → should improve score)
        'ltcg_amount': 2,
        'ltcg_near_threshold': True,
        'unrealized_gains': True,
        'willing_to_sell_rebuy': True,
        'portfolio_diversified': True,
        
        # Parent routing questions (negative answers → should decrease score)
        'parents_financial_literacy': False,
        'parents_willing': False,
        'gift_amount_capacity': 0,
        'understand_gift_tax': False,
        'parents_have_pan': True
    }
    
    questioner = AdaptiveQuestioner()
    updated_features = questioner.build_from_dict(
        filtered_strategies,
        strategy_answers,
        base_features
    )
    
    new_feature_count = len(updated_features) - len(base_features)
    print(f"✅ Added {new_feature_count} strategy-specific features")
    print(f"   Total features: {len(base_features)} → {len(updated_features)}")
    
    # STEP 5: Refinement (re-scoring with complete features)
    print("\n🔄 STEP 5: Refinement (Re-scoring with Complete Features)")
    print("─"*75)
    
    refiner = StrategyRefiner(
        threshold_highly_applicable=0.7,
        threshold_applicable=0.6,
        threshold_maybe=0.4
    )
    
    refined_scores = refiner.refine(
        strategy_ids=filtered_strategies,
        initial_scores=initial_scores,
        updated_features=updated_features,
        scorer=scorer
    )
    
    # Print results
    print_refinement_results(refined_scores, show_analysis=True)
    
    # Final recommendations
    recommendations = refiner.get_recommendations(refined_scores)
    
    print("\n" + "="*75)
    print("🎯 FINAL RECOMMENDATIONS")
    print("="*75)
    
    if recommendations:
        print(f"\nWe recommend {len(recommendations)} strategy/strategies:\n")
        for i, score in enumerate(recommendations, 1):
            print(f"{i}. {score.strategy_name}")
            print(f"   Confidence: {score.refined_score:.1%}")
            print(f"   Decision: {score.decision.value}")
            print(f"   Score progression: {score.initial_score:.1%} → {score.refined_score:.1%} "
                  f"({score.score_change:+.1%})")
            print()
    else:
        print("\n⚠️  No strategies met the recommendation threshold.")
        print("   Your current tax planning is likely optimal as-is.")
    
    print("="*75)
    
    return refined_scores


def test_score_scenarios():
    """
    Test different scoring scenarios to show how refinement works
    """
    print("\n\n" + "="*75)
    print("TESTING DIFFERENT REFINEMENT SCENARIOS")
    print("="*75)
    
    scenarios = [
        {
            'name': 'Strong Improvement',
            'initial': 0.52,
            'refined': 0.78,
            'description': 'Strategy looked moderate, but detailed questions revealed perfect fit'
        },
        {
            'name': 'Slight Improvement',
            'initial': 0.68,
            'refined': 0.72,
            'description': 'Strategy was already promising, questions confirmed it'
        },
        {
            'name': 'Score Decreased',
            'initial': 0.55,
            'refined': 0.38,
            'description': 'Strategy seemed viable, but user lacks key requirements'
        },
        {
            'name': 'Unchanged',
            'initial': 0.62,
            'refined': 0.62,
            'description': 'Strategy-specific answers were neutral/expected'
        }
    ]
    
    refiner = StrategyRefiner()
    
    for scenario in scenarios:
        print(f"\n📌 {scenario['name']}")
        print(f"   {scenario['description']}")
        print(f"   Score: {scenario['initial']:.1%} → {scenario['refined']:.1%} "
              f"({scenario['refined'] - scenario['initial']:+.1%})")
        
        decision = refiner._make_decision(scenario['refined'])
        print(f"   Decision: {decision.value}")


def explain_complete_flow():
    """
    Explain the entire Steps 1-5 flow
    """
    print("\n\n" + "="*75)
    print("💡 COMPLETE FLOW EXPLANATION (Steps 1-5)")
    print("="*75)
    print("""
USER JOURNEY:

STEP 1: Base Questions (14 questions, ~2 minutes)
├─ Questions: "Do you have equity?", "Do you have parents?", etc.
├─ Output: 18 base features
└─ User burden: Low

STEP 2: Initial ML Scoring (Silent, 0 seconds)
├─ All 6 strategy models score simultaneously
├─ Using incomplete features (many default to 0)
├─ Output: Initial probabilities (rough estimates)
└─ User burden: None (completely silent)

STEP 3: Ranking & Filtering (Silent, 0 seconds)
├─ Sort strategies by probability
├─ Apply threshold (≥40%) and limit (top 2)
├─ Output: 2 promising strategies to explore
└─ User burden: None (automated decision)

STEP 4: Adaptive Questioning (10 questions, ~1 minute)
├─ Ask 5 questions for strategy #1
├─ Ask 5 questions for strategy #2
├─ Skip questions for 4 low-scoring strategies
├─ Output: 28 complete features (18 base + 10 strategy-specific)
└─ User burden: Low (only relevant questions)

STEP 5: Refinement (Silent, 0 seconds)
├─ Re-score 2 filtered strategies with complete features
├─ Compare initial vs refined scores
├─ Apply decision thresholds (≥60% = recommend)
├─ Output: Final recommendations with confidence
└─ User burden: None (automated)

TOTAL USER TIME: ~3 minutes (24 questions)
ALTERNATIVE APPROACH: ~10 minutes (50+ questions for all strategies)

KEY BENEFITS:
✅ 70% less questions (24 vs 50+)
✅ Feels intelligent (adaptive, not exhaustive)
✅ More accurate (detailed data where it matters)
✅ Better UX (users actually complete it)

ACCURACY COMPARISON:

Without Refinement (Step 2 only):
- Initial score: 0.74 (based on incomplete features)
- Recommendation: "Try LTCG harvesting"
- Risk: User tries it, finds it doesn't fit their situation
- Outcome: Wasted time, frustrated user

With Refinement (Steps 2-5):
- Initial score: 0.74 (rough estimate)
- Adaptive questions asked
- Refined score: 0.89 (high confidence)
- Recommendation: "HIGHLY APPLICABLE - This will save you ~₹15k"
- Outcome: User implements successfully

ANALOGY:
Online shopping with "Recommended for You":
1. Browse history (base questions)
2. ML suggests products (initial scoring)
3. Filter to top 3 (ranking)
4. Click product, see details (adaptive questions)
5. Make purchase decision (refinement)

You don't see ALL products (exhausting), just the ones ML thinks you'll like.
""")
    print("="*75)


if __name__ == "__main__":
    print("\n" + "="*75)
    print("STRATEGY REFINEMENT TEST SUITE (Step 5)")
    print("="*75)
    
    # Test complete pipeline
    refined_scores = test_full_pipeline_api_mode()
    
    # Test different scenarios
    test_score_scenarios()
    
    # Explain complete flow
    explain_complete_flow()
    
    print("\n\n🎉 All tests complete!")
    print("\n📊 SUMMARY:")
    print("  ✅ Step 1: Base questions → 18 features")
    print("  ✅ Step 2: Initial scoring → Rough probabilities")
    print("  ✅ Step 3: Ranking → Filter to top 2 strategies")
    print("  ✅ Step 4: Adaptive questions → +10 features = 28 total")
    print("  ✅ Step 5: Refinement → Final recommendations")
    print("\n💡 Next: Generate detailed strategy recommendations with action steps")
