#!/usr/bin/env python3
"""
Test script for Step 3: Strategy Ranking

Demonstrates how strategies are ranked, classified, and filtered
after ML scoring in Step 2.

Run: python3 test_ranking.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from advisory.strategy_ranker import StrategyRanker, print_ranked_strategies, ConfidenceLevel


def test_ranking_logic():
    """
    Test the core ranking and filtering logic.
    """
    print("\n" + "="*75)
    print("STEP 3 TEST: Ranking & Filtering")
    print("="*75)
    
    # Simulated scores from Step 2 (ML output)
    scores = {
        'ltcg_optimization': 0.74,           # HIGH confidence
        'senior_parent_insurance': 0.62,     # HIGH confidence
        'parent_investment_routing': 0.52,   # MEDIUM confidence
        'spouse_income_split': 0.48,         # MEDIUM confidence
        'donation_80g': 0.38,                # LOW confidence (below threshold)
        'huf_creation': 0.15                 # LOW confidence (below threshold)
    }
    
    # Strategy metadata
    metadata = [
        {
            'id': 'ltcg_optimization',
            'name': 'LTCG Tax Harvesting',
            'description': 'Optimize long-term capital gains by utilizing ₹1L exemption',
            'category': 'investment'
        },
        {
            'id': 'senior_parent_insurance',
            'name': 'Senior Parent Insurance Strategy',
            'description': 'Optimize 80D by claiming senior parent insurance',
            'category': 'deduction'
        },
        {
            'id': 'parent_investment_routing',
            'name': 'Parent Investment Routing',
            'description': 'Route investments through parents in lower tax bracket',
            'category': 'family_tax_arbitrage'
        },
        {
            'id': 'spouse_income_split',
            'name': 'Spouse Income Splitting',
            'description': 'Split income/investments between spouses for tax optimization',
            'category': 'family_tax_arbitrage'
        },
        {
            'id': 'donation_80g',
            'name': '80G Donation Optimization',
            'description': 'Maximize 80G deductions through strategic donations',
            'category': 'deduction'
        },
        {
            'id': 'huf_creation',
            'name': 'HUF Creation & Tax Savings',
            'description': 'Create Hindu Undivided Family for additional tax benefits',
            'category': 'entity_structuring'
        }
    ]
    
    # Initialize ranker
    ranker = StrategyRanker(
        threshold=0.4,           # 40% minimum probability
        max_strategies=3,        # Maximum 3 strategies to pursue
        min_high_confidence=0.6  # 60% for HIGH confidence
    )
    
    # Rank all strategies
    ranked = ranker.rank(scores, metadata)
    
    # Print full ranking
    print_ranked_strategies(ranked, show_all=True)
    
    # Get filtered strategies for Step 4
    filtered = ranker.filter_for_followup(ranked)
    
    return ranked, filtered


def test_different_thresholds():
    """
    Test how different thresholds affect filtering.
    """
    print("\n\n" + "="*75)
    print("TESTING DIFFERENT THRESHOLDS")
    print("="*75)
    
    scores = {
        'strategy_a': 0.75,
        'strategy_b': 0.55,
        'strategy_c': 0.45,
        'strategy_d': 0.35,
        'strategy_e': 0.25
    }
    
    metadata = [
        {'id': f'strategy_{chr(97+i)}', 'name': f'Strategy {chr(65+i)}', 
         'description': f'Test strategy {chr(65+i)}', 'category': 'test'}
        for i in range(5)
    ]
    
    # Test with threshold = 0.4
    print("\n🔹 Threshold = 0.4, Max = 3")
    ranker1 = StrategyRanker(threshold=0.4, max_strategies=3)
    ranked1 = ranker1.rank(scores, metadata)
    filtered1 = ranker1.filter_for_followup(ranked1)
    print(f"   Strategies to pursue: {len(filtered1)}")
    for s in filtered1:
        print(f"   - {s.name}: {s.probability:.1%}")
    
    # Test with threshold = 0.5
    print("\n🔹 Threshold = 0.5, Max = 3")
    ranker2 = StrategyRanker(threshold=0.5, max_strategies=3)
    ranked2 = ranker2.rank(scores, metadata)
    filtered2 = ranker2.filter_for_followup(ranked2)
    print(f"   Strategies to pursue: {len(filtered2)}")
    for s in filtered2:
        print(f"   - {s.name}: {s.probability:.1%}")
    
    # Test with threshold = 0.6
    print("\n🔹 Threshold = 0.6, Max = 3")
    ranker3 = StrategyRanker(threshold=0.6, max_strategies=3)
    ranked3 = ranker3.rank(scores, metadata)
    filtered3 = ranker3.filter_for_followup(ranked3)
    print(f"   Strategies to pursue: {len(filtered3)}")
    for s in filtered3:
        print(f"   - {s.name}: {s.probability:.1%}")


def explain_step3():
    """
    Explain what Step 3 does and why.
    """
    print("\n\n" + "="*75)
    print("💡 WHAT IS STEP 3 (Ranking & Filtering)?")
    print("="*75)
    print("""
INPUT (from Step 2):
Raw ML scores: {'ltcg_optimization': 0.74, 'parent_routing': 0.52, ...}

STEP 3 PROCESSING:

1. RANKING
   - Sort strategies by probability (highest first)
   - Assign rank numbers: #1, #2, #3, ...

2. CONFIDENCE CLASSIFICATION
   - HIGH (≥60%): Strong match, definitely worth exploring
   - MEDIUM (40-60%): Moderate match, worth considering
   - LOW (<40%): Poor match, not worth user's time

3. FILTERING
   - Apply threshold: Only keep prob ≥ 0.4 (configurable)
   - Apply limit: Maximum 3 strategies (avoid overwhelming user)
   - Remove LOW confidence strategies

4. CATEGORIZATION
   - Group by confidence level for UI presentation
   - Generate summary statistics

OUTPUT:
List of 2-3 strategies to pursue in Step 4 (adaptive questioning)

WHY THIS MATTERS:
- User answered 14 base questions
- ML scored 6 strategies silently
- Step 3 intelligently decides: "Ask follow-up for top 2, ignore the rest"
- User only sees 2 strategies, not all 6
- Saves time, improves UX

BUSINESS LOGIC:
- Threshold (0.4): Balances recall vs precision
  - Too low (0.2): Too many false positives, waste user time
  - Too high (0.7): Miss good opportunities
  - 0.4 = sweet spot for "worth exploring"

- Max strategies (3): Cognitive load limit
  - More than 3 = decision paralysis
  - 2-3 = actionable, focused recommendations

- High confidence cutoff (0.6): Clear signal
  - 60%+ = "You should definitely consider this"
  - 40-60% = "This might be relevant"
  - <40% = "Probably not for you"
""")
    print("="*75)


if __name__ == "__main__":
    # Test main ranking logic
    ranked, filtered = test_ranking_logic()
    
    # Test different threshold scenarios
    test_different_thresholds()
    
    # Explain the concept
    explain_step3()
    
    print("\n\n✅ Step 3 testing complete!")
    print(f"📤 {len(filtered)} strategies will move to Step 4 for adaptive questioning")
    print("\nNext: Step 4 - Ask strategy-specific questions for these filtered strategies")
