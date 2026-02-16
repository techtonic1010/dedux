"""
Strategy Refinement - Step 5: Re-scoring with Complete Features

Takes updated feature dictionary from Step 4 and re-scores ONLY the
filtered strategies to get refined probability estimates.

KEY BEHAVIOR:
- Only re-scores strategies that got follow-up questions (2-3 strategies)
- Uses complete feature data (base + strategy-specific)
- Compares initial vs refined scores
- Makes final applicability decision based on thresholds
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum


class ApplicabilityDecision(Enum):
    """Final decision on strategy applicability"""
    HIGHLY_APPLICABLE = "HIGHLY_APPLICABLE"     # prob >= 0.7
    APPLICABLE = "APPLICABLE"                   # 0.6 <= prob < 0.7
    MAYBE_APPLICABLE = "MAYBE_APPLICABLE"       # 0.4 <= prob < 0.6
    NOT_APPLICABLE = "NOT_APPLICABLE"           # prob < 0.4


@dataclass
class RefinedScore:
    """
    Represents a strategy's score before and after refinement.
    
    Shows how additional questions improved the prediction accuracy.
    """
    strategy_id: str
    strategy_name: str
    initial_score: float      # From Step 2 (incomplete features)
    refined_score: float      # From Step 5 (complete features)
    score_change: float       # refined - initial
    decision: ApplicabilityDecision
    
    def is_applicable(self) -> bool:
        """
        Final decision: Should we recommend this strategy?
        
        THRESHOLDS:
        - >= 0.6: YES (APPLICABLE or HIGHLY_APPLICABLE)
        - < 0.6: NO or MAYBE
        """
        return self.decision in [
            ApplicabilityDecision.HIGHLY_APPLICABLE,
            ApplicabilityDecision.APPLICABLE
        ]
    
    def __repr__(self):
        return f"<RefinedScore: {self.strategy_name} {self.initial_score:.2f}→{self.refined_score:.2f} ({self.decision.value})>"


class StrategyRefiner:
    """
    Re-scores strategies with complete feature data.
    
    This is where we validate that the initial ML hunch (Step 2) was correct
    by re-evaluating with detailed information from Step 4.
    """
    
    def __init__(self, 
                 threshold_highly_applicable: float = 0.7,
                 threshold_applicable: float = 0.6,
                 threshold_maybe: float = 0.4):
        """
        Args:
            threshold_highly_applicable: Score for HIGHLY_APPLICABLE (default 0.7)
            threshold_applicable: Score for APPLICABLE (default 0.6)
            threshold_maybe: Score for MAYBE_APPLICABLE (default 0.4)
        """
        self.threshold_highly_applicable = threshold_highly_applicable
        self.threshold_applicable = threshold_applicable
        self.threshold_maybe = threshold_maybe
    
    def refine(self,
               strategy_ids: List[str],
               initial_scores: Dict[str, float],
               updated_features: Dict[str, int],
               scorer) -> List[RefinedScore]:
        """
        MAIN REFINEMENT FUNCTION
        
        Re-scores filtered strategies with complete feature data.
        
        Args:
            strategy_ids: Strategies that got follow-up questions (from Step 3)
                         Example: ['ltcg_optimization', 'parent_investment_routing']
            initial_scores: Original scores from Step 2 with incomplete features
                           Example: {'ltcg_optimization': 0.74, 'parent_investment_routing': 0.52}
            updated_features: Feature dict after Step 4 (base + strategy-specific)
                             Example: 28 features instead of 18
            scorer: StrategyScorer instance (to re-run models)
        
        Returns:
            List of RefinedScore objects showing initial→refined progression
        
        PROCESS:
        1. Re-score ONLY the filtered strategies (not all 6)
        2. Compare initial vs refined scores
        3. Apply decision thresholds
        4. Return refined scores with applicability decisions
        """
        refined_scores = []
        
        for strategy_id in strategy_ids:
            # Get initial score (from Step 2)
            initial_score = initial_scores.get(strategy_id, 0.0)
            
            # Re-score with complete features
            # We score all strategies but only care about these filtered ones
            all_refined_scores = scorer.score_all_strategies(updated_features)
            refined_score = all_refined_scores.get(strategy_id, 0.0)
            
            # Calculate change
            score_change = refined_score - initial_score
            
            # Make decision
            decision = self._make_decision(refined_score)
            
            # Get strategy name
            strategy_name = next(
                (s['name'] for s in scorer.strategies if s['id'] == strategy_id),
                strategy_id
            )
            
            refined_scores.append(RefinedScore(
                strategy_id=strategy_id,
                strategy_name=strategy_name,
                initial_score=initial_score,
                refined_score=refined_score,
                score_change=score_change,
                decision=decision
            ))
        
        # Sort by refined score (highest first)
        refined_scores.sort(key=lambda s: s.refined_score, reverse=True)
        
        return refined_scores
    
    def _make_decision(self, score: float) -> ApplicabilityDecision:
        """
        Convert probability score to applicability decision.
        
        THRESHOLDS:
        - >= 0.7: HIGHLY_APPLICABLE - Strong recommendation
        - 0.6-0.7: APPLICABLE - Recommend
        - 0.4-0.6: MAYBE_APPLICABLE - Consider
        - < 0.4: NOT_APPLICABLE - Don't recommend
        """
        if score >= self.threshold_highly_applicable:
            return ApplicabilityDecision.HIGHLY_APPLICABLE
        elif score >= self.threshold_applicable:
            return ApplicabilityDecision.APPLICABLE
        elif score >= self.threshold_maybe:
            return ApplicabilityDecision.MAYBE_APPLICABLE
        else:
            return ApplicabilityDecision.NOT_APPLICABLE
    
    def categorize_by_decision(self, 
                               refined_scores: List[RefinedScore]) -> Dict[ApplicabilityDecision, List[RefinedScore]]:
        """
        Group strategies by final decision.
        
        Useful for UI presentation.
        """
        categorized = {
            ApplicabilityDecision.HIGHLY_APPLICABLE: [],
            ApplicabilityDecision.APPLICABLE: [],
            ApplicabilityDecision.MAYBE_APPLICABLE: [],
            ApplicabilityDecision.NOT_APPLICABLE: []
        }
        
        for score in refined_scores:
            categorized[score.decision].append(score)
        
        return categorized
    
    def get_recommendations(self, 
                           refined_scores: List[RefinedScore]) -> List[RefinedScore]:
        """
        Filter to strategies we should actually recommend.
        
        Returns only HIGHLY_APPLICABLE and APPLICABLE strategies.
        """
        return [
            s for s in refined_scores
            if s.decision in [
                ApplicabilityDecision.HIGHLY_APPLICABLE,
                ApplicabilityDecision.APPLICABLE
            ]
        ]
    
    def analyze_score_changes(self, 
                             refined_scores: List[RefinedScore]) -> Dict:
        """
        Analyze how scores changed after refinement.
        
        Returns:
            {
                'total_strategies': 2,
                'scores_improved': 1,
                'scores_decreased': 1,
                'avg_change': 0.05,
                'max_improvement': 0.12,
                'max_decrease': -0.03
            }
        """
        changes = [s.score_change for s in refined_scores]
        
        return {
            'total_strategies': len(refined_scores),
            'scores_improved': sum(1 for c in changes if c > 0),
            'scores_decreased': sum(1 for c in changes if c < 0),
            'scores_unchanged': sum(1 for c in changes if c == 0),
            'avg_change': sum(changes) / len(changes) if changes else 0,
            'max_improvement': max(changes) if changes else 0,
            'max_decrease': min(changes) if changes else 0
        }


def print_refinement_results(refined_scores: List[RefinedScore],
                            show_analysis: bool = True):
    """
    Pretty print refinement results with before/after comparison.
    
    Args:
        refined_scores: List from refiner.refine()
        show_analysis: Whether to show score change analysis
    """
    print("\n" + "="*75)
    print("🔄 STEP 5: STRATEGY REFINEMENT (Re-scoring with Complete Data)")
    print("="*75)
    
    print("\n" + "─"*75)
    print(f"{'Strategy':<40} {'Initial':>10} {'Refined':>10} {'Change':>8} {'Decision':<15}")
    print("─"*75)
    
    for score in refined_scores:
        # Visual indicators
        if score.score_change > 0:
            change_indicator = "↑"
        elif score.score_change < 0:
            change_indicator = "↓"
        else:
            change_indicator = "→"
        
        # Decision icon
        if score.decision == ApplicabilityDecision.HIGHLY_APPLICABLE:
            decision_icon = "🟢"
        elif score.decision == ApplicabilityDecision.APPLICABLE:
            decision_icon = "🟢"
        elif score.decision == ApplicabilityDecision.MAYBE_APPLICABLE:
            decision_icon = "🟡"
        else:
            decision_icon = "🔴"
        
        print(f"{score.strategy_name:<40} "
              f"{score.initial_score:>9.1%} "
              f"{score.refined_score:>9.1%} "
              f"{change_indicator}{abs(score.score_change):>6.1%} "
              f"{decision_icon} {score.decision.value}")
    
    print("─"*75)
    
    # Show recommendations
    refiner = StrategyRefiner()
    recommendations = refiner.get_recommendations(refined_scores)
    
    if recommendations:
        print("\n✅ RECOMMENDED STRATEGIES:")
        for s in recommendations:
            print(f"  • {s.strategy_name} ({s.refined_score:.1%} confidence)")
    else:
        print("\n⚠️  No strategies meet recommendation threshold")
    
    # Score change analysis
    if show_analysis and refined_scores:
        print("\n📊 SCORE CHANGE ANALYSIS:")
        analysis = refiner.analyze_score_changes(refined_scores)
        
        print(f"  Total strategies refined: {analysis['total_strategies']}")
        print(f"  Scores improved: {analysis['scores_improved']}")
        print(f"  Scores decreased: {analysis['scores_decreased']}")
        print(f"  Scores unchanged: {analysis['scores_unchanged']}")
        print(f"  Average change: {analysis['avg_change']:+.1%}")
        
        if analysis['max_improvement'] > 0:
            print(f"  Largest improvement: +{analysis['max_improvement']:.1%}")
        if analysis['max_decrease'] < 0:
            print(f"  Largest decrease: {analysis['max_decrease']:.1%}")
    
    print("\n" + "="*75)


def explain_refinement_logic():
    """
    Explain why scores change between initial and refined.
    """
    print("\n" + "="*75)
    print("💡 WHY DO SCORES CHANGE AFTER REFINEMENT?")
    print("="*75)
    print("""
INITIAL SCORING (Step 2):
- Used only 18 base features (incomplete data)
- Model made prediction with MISSING features defaulted to 0
- Example: LTCG model wanted 'ltcg_near_threshold' but got 0
- Score: 0.74 (educated guess, but uncertain)

REFINED SCORING (Step 5):
- Used 28 complete features (base + strategy-specific)
- Model has ALL the features it was trained on
- Example: LTCG model now has 'ltcg_near_threshold=1' (user confirmed)
- Score: 0.89 (confident prediction with full data)

POSSIBLE OUTCOMES:

1. SCORE INCREASES (↑)
   - Strategy was promising, detailed questions confirm it
   - Example: LTCG 0.74 → 0.89 (+0.15)
   - Means: User's specific situation matches strategy well

2. SCORE DECREASES (↓)
   - Strategy looked good on surface, but details reveal issues
   - Example: Parent routing 0.52 → 0.38 (-0.14)
   - Means: Parents unwilling to cooperate, strategy won't work

3. SCORE UNCHANGED (→)
   - Rare, but happens when strategy-specific answers were neutral
   - Model's initial guess was accurate

DECISION THRESHOLDS:

HIGHLY_APPLICABLE (≥0.7): 🟢
- "This strategy is excellent for you"
- High confidence recommendation
- Should definitely implement

APPLICABLE (0.6-0.7): 🟢
- "This strategy should work well for you"
- Solid recommendation
- Worth implementing

MAYBE_APPLICABLE (0.4-0.6): 🟡
- "This strategy might work, but uncertain"
- Consider with caution
- May need more analysis or CA consultation

NOT_APPLICABLE (<0.4): 🔴
- "This strategy is not suitable for you"
- Don't recommend
- Would waste user's time or be ineffective

WHY THIS MATTERS:

Without refinement:
- Recommend LTCG to everyone with equity (false positives)
- User tries strategy, realizes it doesn't fit their situation
- Wasted time and effort

With refinement:
- Initial score 0.74 → Ask detailed questions → Refined score 0.89
- High confidence this strategy will actually work for this specific user
- User implements, saves real money

ANALOGY:
Doctor screening vs diagnosis:
- Step 2: Blood test shows "possible diabetes" (initial score)
- Step 4: Detailed glucose monitoring, lifestyle questions
- Step 5: Confirmed diagnosis with confidence level (refined score)
""")
    print("="*75)


if __name__ == "__main__":
    """Demo: Show refinement with simulated score changes"""
    
    print("\n🧪 TESTING STRATEGY REFINEMENT (Step 5)\n")
    
    # Simulate initial scores from Step 2
    initial_scores = {
        'ltcg_optimization': 0.74,
        'parent_investment_routing': 0.52
    }
    
    # Simulate refined scores (after asking detailed questions)
    # LTCG improved (user confirmed near threshold, willing to act)
    # Parent routing decreased (parents unwilling to cooperate)
    simulated_refined_scores = {
        'ltcg_optimization': 0.89,      # ↑ Improved
        'parent_investment_routing': 0.38  # ↓ Decreased
    }
    
    print("SIMULATION:")
    print("  Step 2 (initial): LTCG=74%, Parent=52%")
    print("  Step 4: Asked detailed questions")
    print("  Step 5 (refined): LTCG=89% ↑, Parent=38% ↓")
    
    # Create refined score objects manually for demo
    refined_scores = []
    
    refiner = StrategyRefiner()
    
    for strategy_id in initial_scores.keys():
        initial = initial_scores[strategy_id]
        refined = simulated_refined_scores[strategy_id]
        
        refined_scores.append(RefinedScore(
            strategy_id=strategy_id,
            strategy_name=strategy_id.replace('_', ' ').title(),
            initial_score=initial,
            refined_score=refined,
            score_change=refined - initial,
            decision=refiner._make_decision(refined)
        ))
    
    # Print results
    print_refinement_results(refined_scores, show_analysis=True)
    
    # Explain the logic
    explain_refinement_logic()
    
    print("\n✅ Step 5 demo complete!")
    print("\nNext: Step 6 - Final decision and recommendation generation")
