#!/usr/bin/env python3
"""
Interactive CA-Style Tax Advisory System Test
6-Step Pipeline: Base Questions → ML Scoring → Ranking → Adaptive Questions → Refinement → Recommendations
"""

import sys
import os

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from backend.advisory.feature_builder import FeatureBuilder
from backend.advisory.strategy_scorer import StrategyScorer
from backend.advisory.strategy_ranker import StrategyRanker
from backend.advisory.adaptive_questioner import AdaptiveQuestioner
from backend.advisory.strategy_refiner import StrategyRefiner
from backend.advisory.recommendation_generator import RecommendationGenerator


def ask_question(question_text, question_type='text', options=None):
    """Helper to ask questions with validation"""
    while True:
        if options:
            print(f"\n{question_text}")
            for i, option in enumerate(options, 1):
                print(f"  {i}. {option}")
            response = input("Enter choice (number): ").strip()
            try:
                idx = int(response) - 1
                if 0 <= idx < len(options):
                    return options[idx]
                print("Invalid choice. Try again.")
            except ValueError:
                print("Please enter a number.")
        elif question_type == 'yes_no':
            response = input(f"{question_text} (yes/no): ").strip().lower()
            if response in ['yes', 'y', 'no', 'n']:
                return 'yes' if response in ['yes', 'y'] else 'no'
            print("Please enter yes or no.")
        elif question_type == 'number':
            response = input(f"{question_text}: ").strip()
            try:
                return float(response)
            except ValueError:
                print("Please enter a valid number.")
        else:
            response = input(f"{question_text}: ").strip()
            if response:
                return response
            print("Please provide an answer.")


def main():
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║           DEDUX - CA-STYLE TAX ADVISORY SYSTEM                     ║")
    print("║         Interactive 6-Step ML-Powered Recommendation Engine        ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print()
    print("This system will:")
    print("  1. Ask you 14 base questions")
    print("  2. Score 17 tax strategies using ML models")
    print("  3. Filter top strategies for you")
    print("  4. Ask strategy-specific questions (5-6 per strategy)")
    print("  5. Refine recommendations based on your answers")
    print("  6. Generate CA-quality implementation guides")
    print()
    input("Press Enter to begin...")
    
    # ========================================================================
    # STEP 1: BASE QUESTIONS
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 1/6: BASE QUESTIONS (14 questions)")
    print("="*70)
    
    answers = {}
    
    print("\n--- INVESTMENTS & ASSETS ---")
    answers['equity_holdings'] = ask_question("Do you hold equity/stocks?", 'yes_no')
    answers['donation_this_year'] = ask_question("Did you donate to charity this year?", 'yes_no')
    
    print("\n--- FAMILY DETAILS ---")
    answers['has_adult_children'] = ask_question("Do you have adult children (18+)?", 'yes_no')
    answers['has_parents'] = ask_question("Do you have parents?", 'yes_no')
    if answers['has_parents'] == 'yes':
        answers['parents_age_above_60'] = ask_question("Are your parents above 60?", 'yes_no')
    else:
        answers['parents_age_above_60'] = 'no'
    answers['married'] = ask_question("Are you married?", 'yes_no')
    
    print("\n--- PROPERTY & HOUSING ---")
    answers['has_house'] = ask_question("Do you own a house?", 'yes_no')
    if answers['has_house'] == 'yes':
        answers['has_home_loan'] = ask_question("Do you have a home loan?", 'yes_no')
    else:
        answers['has_home_loan'] = 'no'
    
    print("\n--- PERSONAL & WORK ---")
    answers['has_health_issues'] = ask_question("Do you have any health issues?", 'yes_no')
    answers['works_in_metro'] = ask_question("Do you work in a metro city?", 'yes_no')
    
    print("\n--- INCOME & TAX ---")
    answers['income_bracket'] = ask_question(
        "What is your income bracket?",
        options=['below_5L', '5L_to_10L', 'above_10L']
    )
    answers['has_hra_component'] = ask_question("Does your salary have HRA component?", 'yes_no')
    answers['has_nps_account'] = ask_question("Do you have an NPS account?", 'yes_no')
    answers['tax_regime'] = ask_question(
        "Which tax regime do you prefer?",
        options=['old', 'new']
    )
    
    print("\n--- INCOME DETAILS ---")
    salary = ask_question("Annual Salary (₹)", 'number')
    rent = 0
    if answers['has_hra_component'] == 'yes':
        rent = ask_question("Monthly Rent Paid (₹)", 'number')
    other_income = ask_question("Other Income - FD/Dividends (₹, enter 0 if none)", 'number')
    
    # ========================================================================
    # STEP 2: ML SCORING (Silent)
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 2/6: ML-POWERED STRATEGY SCORING")
    print("="*70)
    print("🤖 Running 17 XGBoost models to analyze your profile...")
    
    builder = FeatureBuilder()
    features = builder.build_from_dict(answers)
    features = builder.add_income_features(features, {
        'salary': salary,
        'rent': rent,
        'other_income': other_income
    })
    
    scorer = StrategyScorer()
    scores = scorer.score_all_strategies(features)
    
    print(f"✓ Analyzed {len(scores)} tax-saving strategies")
    print()
    
    # Show ALL scores for transparency
    print("ALL STRATEGY SCORES:")
    print("-" * 70)
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    for strategy_id, score in sorted_scores:
        strategy_info = next((s for s in scorer.strategies if s['id'] == strategy_id), None)
        name = strategy_info['name'] if strategy_info else strategy_id
        status = "✅ PASS" if score >= 0.10 else "❌ FILTERED OUT"
        print(f"  {name:<45} {score:>6.3f}  {status}")
    
    # ========================================================================
    # STEP 3: RANKING & FILTERING
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 3/6: RANKING & FILTERING")
    print("="*70)
    print(f"📊 Threshold: 0.10 | Max strategies: 3")
    print()
    
    ranker = StrategyRanker(threshold=0.10, max_strategies=3)
    ranked_strategies = ranker.rank(scores, scorer.strategies)
    filtered_strategies = ranker.filter_for_followup(ranked_strategies)
    
    if not filtered_strategies:
        print("❌ No strategies scored above threshold (0.35)")
        print("   Your profile might not fit standard tax-saving strategies.")
        return
    
    print(f"✓ Filtered to {len(filtered_strategies)} high-potential strategies")
    print()
    print("TOP STRATEGIES FOR YOU:")
    for i, strategy in enumerate(filtered_strategies, 1):
        print(f"  {i}. {strategy.name} (Score: {strategy.probability:.2f}, Confidence: {strategy.confidence})")
    
    # Combine features before adaptive questions
    all_features_step3 = {**features}
    all_features_step3['salary'] = salary
    all_features_step3['rent'] = rent
    all_features_step3['other_income'] = other_income
    
    # ========================================================================
    # STEP 4: ADAPTIVE QUESTIONS (Strategy-Specific)
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 4/6: ADAPTIVE QUESTIONING")
    print("="*70)
    print(f"Now asking 5-6 specific questions for each of {len(filtered_strategies)} strategies...")
    
    questioner = AdaptiveQuestioner()
    
    # Extract strategy IDs
    strategy_ids = [s.strategy_id for s in filtered_strategies]
    
    # Ask questions and get additional features
    additional_answers = questioner.ask_for_strategies(strategy_ids, all_features_step3)
    
    print(f"\n✓ Collected {len(additional_answers)} additional data points")
    
    # ========================================================================
    # STEP 5: REFINEMENT
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 5/6: REFINING RECOMMENDATIONS")
    print("="*70)
    print("🔄 Re-scoring strategies with complete information...")
    
    # Combine all features
    all_features = {**features, **additional_answers}
    all_features['salary'] = salary
    all_features['rent'] = rent
    all_features['other_income'] = other_income
    
    # Prepare inputs for refiner
    strategy_ids = [s.strategy_id for s in filtered_strategies]
    initial_scores = {s.strategy_id: s.probability for s in filtered_strategies}
    
    refiner = StrategyRefiner(
        threshold_highly_applicable=0.4,  # Strategies >= 0.4
        threshold_applicable=0.2,          # Strategies 0.2-0.4
        threshold_maybe=0.1                # Strategies 0.1-0.2 (all top 3 get plans)
    )
    final_strategies = refiner.refine(strategy_ids, initial_scores, all_features, scorer)
    
    print(f"✓ Finalized {len(final_strategies)} recommendations")
    
    # ========================================================================
    # STEP 6: GENERATE CA-QUALITY RECOMMENDATIONS
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 6/6: GENERATING RECOMMENDATIONS")
    print("="*70)
    
    generator = RecommendationGenerator()
    recommendations = generator.generate(final_strategies)
    
    print(f"✓ Generated {len(recommendations)} detailed implementation guides")
    print()
    
    # ========================================================================
    # DISPLAY FINAL RECOMMENDATIONS
    # ========================================================================
    print("\n" + "╔"+"═"*68+"╗")
    print("║" + " "*15 + "YOUR PERSONALIZED TAX-SAVING PLAN" + " "*20 + "║")
    print("╚"+"═"*68+"╝")
    print()
    
    for i, rec in enumerate(recommendations, 1):
        print("="*70)
        print(f"STRATEGY #{i}: {rec['name']}")
        print("="*70)
        print()
        
        print(f"📋 DESCRIPTION:")
        print(f"   {rec['short_description']}")
        print()
        
        print(f"💰 ESTIMATED SAVINGS:")
        savings = rec['estimated_savings_range']
        print(f"   Min: ₹{savings['min']:,} | Typical: ₹{savings['typical']:,} | Max: ₹{savings['max']:,}")
        print()
        
        print(f"📊 COMPLEXITY: {rec['complexity']} | ⏱️ TIMELINE: {rec['timeline']}")
        print()
        
        print(f"📝 IMPLEMENTATION STEPS:")
        for j, step in enumerate(rec['implementation_steps'], 1):
            print(f"   {j}. {step}")
        print()
        
        print(f"✅ REQUIREMENTS:")
        for req in rec['requirements']:
            print(f"   • {req}")
        print()
        
        print(f"📄 DOCUMENTATION NEEDED:")
        for doc in rec['documentation_needed']:
            print(f"   • {doc}")
        print()
        
        print(f"⚠️ RISKS & WARNINGS:")
        for risk in rec['risks_and_warnings']:
            print(f"   {risk}")
        print()
        
        print(f"⚖️ LEGAL VALIDITY:")
        print(f"   {rec['legal_validity']}")
        print()
    
    print("="*70)
    print("✅ ADVISORY COMPLETE!")
    print("="*70)
    print()
    print("💡 Next Steps:")
    print("   1. Review each strategy carefully")
    print("   2. Consult with your employer/family for implementation")
    print("   3. Keep all documentation ready")
    print("   4. File ITR with these deductions")
    print()
    print("⚠️  Disclaimer: This is AI-powered advisory. Please consult a CA")
    print("              for personalized advice and legal compliance.")
    

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Advisory cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
