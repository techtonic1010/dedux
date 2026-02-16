#!/usr/bin/env python3
"""
Test script for Step 4: Adaptive Questioning

Demonstrates how strategy-specific questions are asked ONLY for
promising strategies identified in Step 3.

Run: python3 test_adaptive_questions.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from advisory.adaptive_questioner import AdaptiveQuestioner, print_feature_updates


def test_interactive_mode():
    """
    Test interactive questioning (user types answers)
    """
    print("\n" + "="*70)
    print("STEP 4 TEST: Adaptive Questioning (Interactive Mode)")
    print("="*70)
    
    # Simulate base features from Step 1
    base_features = {
        'has_equity_holdings': 1,
        'has_donations': 0,
        'has_adult_children': 0,
        'has_parents': 1,
        'parents_income_bracket': 0,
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
        'tax_bracket': 2
    }
    
    print("\n📋 CONTEXT:")
    print("  - Step 1 collected 14 base questions → 18 features")
    print("  - Step 2 scored all 6 strategies using these features")
    print("  - Step 3 filtered to 2 promising strategies")
    
    # Simulated filtered strategies from Step 3
    filtered_strategies = ['ltcg_optimization', 'parent_investment_routing']
    
    print(f"\n🎯 STEP 3 OUTPUT: {len(filtered_strategies)} strategies to explore:")
    print("  1. LTCG Tax Harvesting (74% probability)")
    print("  2. Parent Investment Routing (52% probability)")
    
    # Initialize questioner
    questioner = AdaptiveQuestioner()
    question_count = questioner.get_question_count(filtered_strategies)
    
    print(f"\n📊 STEP 4 WILL ASK: ~{question_count} strategy-specific questions")
    print("  (Instead of 30+ if we asked about ALL 6 strategies)")
    
    print("\n" + "="*70)
    input("Press Enter to start adaptive questioning...")
    
    # Ask questions
    updated_features = questioner.ask_for_strategies(
        filtered_strategies,
        base_features
    )
    
    # Show what was added
    print_feature_updates(base_features, updated_features)
    
    print("\n✅ Interactive test complete!")
    return updated_features


def test_api_mode():
    """
    Test building features from pre-collected answers (API mode)
    """
    print("\n\n" + "="*70)
    print("STEP 4 TEST: Adaptive Questioning (API Mode)")
    print("="*70)
    
    # Base features from Step 1
    base_features = {
        'has_equity_holdings': 1,
        'has_parents': 1,
        'parents_income_bracket': 0,
        'is_married': 1,
        'spouse_has_income': 0,
        'tax_bracket': 2,
        'gross_total_income': 1200000
    }
    
    # Filtered strategies from Step 3
    filtered_strategies = ['ltcg_optimization', 'parent_investment_routing']
    
    # Pre-collected answers (from API/form submission)
    strategy_answers = {
        # LTCG questions
        'ltcg_amount': 2,  # ₹1L-2L
        'ltcg_near_threshold': True,
        'unrealized_gains': True,
        'willing_to_sell_rebuy': True,
        'portfolio_diversified': True,
        
        # Parent routing questions
        'parents_financial_literacy': True,
        'parents_willing': True,
        'gift_amount_capacity': 1,  # ₹50k-1L
        'understand_gift_tax': True,
        'parents_have_pan': True
    }
    
    print("\nInput (API payload):")
    print(f"  Base features: {len(base_features)} items")
    print(f"  Filtered strategies: {filtered_strategies}")
    print(f"  Strategy answers: {len(strategy_answers)} items")
    
    # Build updated features
    questioner = AdaptiveQuestioner()
    updated_features = questioner.build_from_dict(
        filtered_strategies,
        strategy_answers,
        base_features
    )
    
    # Show updates
    print_feature_updates(base_features, updated_features)
    
    print("\n✅ API mode test complete!")
    return updated_features


def explain_step4():
    """
    Explain what Step 4 does and why it matters
    """
    print("\n\n" + "="*70)
    print("💡 WHAT IS STEP 4 (Adaptive Questioning)?")
    print("="*70)
    print("""
INPUT (from Step 3):
Filtered strategies: ['ltcg_optimization', 'parent_investment_routing']

STEP 4 PROCESSING:

1. LOAD STRATEGY-SPECIFIC QUESTIONS
   - LTCG strategy: 5 questions (amount, threshold, willing to sell, etc.)
   - Parent routing: 5 questions (parent willingness, gift capacity, etc.)

2. ASK ONLY RELEVANT QUESTIONS
   - User already answered 14 base questions
   - Now asking 10 strategy-specific questions (5 per strategy)
   - NOT asking about HUF, spouse split, donations, senior insurance
     (those scored low, user never sees them)

3. UPDATE FEATURE DICTIONARY
   - Start: 18 features from base questions
   - Add: 10 features from strategy questions
   - End: 28 features total

4. HANDLE CONDITIONAL LOGIC
   - Example: "If paying parent insurance → ask premium amount"
   - Skip irrelevant questions automatically

OUTPUT:
Updated feature dict ready for re-scoring in Step 5

WHY THIS IS "ADAPTIVE":

Traditional approach (BAD UX):
- Ask 50 questions covering ALL strategies upfront
- User answers questions about HUF even if it doesn't apply
- Exhausting, feels like tax return form

Our approach (GOOD UX):
- Ask 14 base questions once
- ML identifies 2 promising strategies
- Ask 10 targeted questions only for those 2
- Total: 24 questions instead of 50+
- Feels intelligent and personalized

ANALOGY:
Like a good doctor:
1. Basic checkup (base questions)
2. Identify potential issues (ML scoring)
3. Deep dive only into concerning areas (adaptive questions)
4. Don't waste time testing for diseases you clearly don't have

KEY BENEFITS:
✅ Reduced user burden (24 vs 50+ questions)
✅ Feels intelligent (asks relevant questions)
✅ Better completion rates (users don't abandon)
✅ More accurate final recommendations (detailed data where it matters)
""")
    print("="*70)


def show_question_breakdown():
    """
    Show which questions belong to which strategy
    """
    print("\n\n" + "="*70)
    print("📋 STRATEGY-SPECIFIC QUESTIONS BREAKDOWN")
    print("="*70)
    
    questioner = AdaptiveQuestioner()
    
    for strategy_id, config in questioner.strategy_questions.items():
        name = config['name']
        questions = config['questions']
        
        print(f"\n🔹 {name} ({strategy_id})")
        print(f"   {len(questions)} questions:")
        
        for i, q in enumerate(questions, 1):
            conditional = " [conditional]" if 'conditional' in q else ""
            print(f"   {i}. {q['text']}{conditional}")
    
    print("\n" + "="*70)
    print("Total strategies: 6")
    print("Total potential questions: ~30")
    print("\nBut user only answers questions for 2-3 top strategies!")
    print("="*70)


if __name__ == "__main__":
    print("\n" + "="*70)
    print("ADAPTIVE QUESTIONING TEST SUITE (Step 4)")
    print("="*70)
    
    # Show question breakdown first
    show_question_breakdown()
    
    print("\n\nChoose test mode:")
    print("  1. Interactive (type answers in terminal)")
    print("  2. API mode (use pre-defined answers)")
    print("  3. Explain Step 4 concept")
    print("  4. Run all tests")
    
    choice = input("\nSelect (1/2/3/4): ").strip()
    
    if choice == "1":
        test_interactive_mode()
    elif choice == "2":
        test_api_mode()
    elif choice == "3":
        explain_step4()
    elif choice == "4":
        test_api_mode()
        explain_step4()
    else:
        print("Invalid choice")
    
    print("\n\n🎉 Step 4 testing complete!")
    print("\nNext: Step 5 - Re-score strategies with complete feature data")
