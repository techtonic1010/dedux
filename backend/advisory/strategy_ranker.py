"""
Strategy Ranker - Step 3: Ranking & Filtering

Takes raw probability scores from Step 2 and applies business logic to:
1. Rank strategies by probability (highest first)
2. Apply filtering rules (threshold, max strategies)
3. Categorize by confidence level
4. Prepare decision-ready output for Step 4

This is the "decision layer" between ML scoring and user interaction.
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class ConfidenceLevel(Enum):
    """Strategy confidence classification"""
    HIGH = "HIGH"           # prob >= 0.6 - Strongly recommended
    MEDIUM = "MEDIUM"       # 0.4 <= prob < 0.6 - Worth exploring
    LOW = "LOW"             # prob < 0.4 - Not recommended


@dataclass
class RankedStrategy:
    """
    Represents a strategy with its score and metadata.
    
    This is the output format for Step 3 - clean and decision-ready.
    """
    strategy_id: str
    name: str
    description: str
    category: str
    probability: float
    confidence: ConfidenceLevel
    rank: int  # 1 = highest probability
    
    def should_ask_questions(self) -> bool:
        """
        Decide if this strategy warrants follow-up questions.
        
        BUSINESS LOGIC:
        - HIGH confidence (≥0.6): YES - strong candidate
        - MEDIUM confidence (0.4-0.6): YES - worth exploring
        - LOW confidence (<0.4): NO - not worth user's time
        """
        return self.confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM]
    
    def __repr__(self):
        return f"<RankedStrategy #{self.rank}: {self.name} ({self.probability:.1%})>"


class StrategyRanker:
    """
    Ranks and filters strategies based on ML scores.
    
    This implements the business logic layer - deciding which strategies
    deserve user attention and which should be silently discarded.
    """
    
    def __init__(self, 
                 threshold: float = 0.4,
                 max_strategies: int = 3,
                 min_high_confidence: float = 0.6):
        """
        Args:
            threshold: Minimum probability to consider (default 0.4 = 40%)
            max_strategies: Maximum strategies to present to user (default 3)
            min_high_confidence: Threshold for HIGH confidence classification (default 0.6)
        """
        self.threshold = threshold
        self.max_strategies = max_strategies
        self.min_high_confidence = min_high_confidence
    
    def rank(self, 
             scores: Dict[str, float], 
             strategy_metadata: List[Dict]) -> List[RankedStrategy]:
        """
        MAIN RANKING FUNCTION
        
        Takes raw probability scores and strategy metadata,
        returns ranked and classified strategies.
        
        Args:
            scores: Dict from Step 2: {'ltcg_optimization': 0.74, ...}
            strategy_metadata: List of strategy definitions from registry
        
        Returns:
            List of RankedStrategy objects, sorted by probability (high to low)
        
        Example output:
        [
            RankedStrategy(
                strategy_id='ltcg_optimization',
                name='LTCG Tax Harvesting',
                probability=0.74,
                confidence=HIGH,
                rank=1
            ),
            RankedStrategy(
                strategy_id='parent_investment_routing',
                name='Parent Investment Routing',
                probability=0.52,
                confidence=MEDIUM,
                rank=2
            ),
            ...
        ]
        """
        ranked_strategies = []
        
        # Create RankedStrategy objects
        for strategy_id, probability in scores.items():
            # Find metadata
            metadata = next(
                (s for s in strategy_metadata if s['id'] == strategy_id),
                {}
            )
            
            # Classify confidence
            confidence = self._classify_confidence(probability)
            
            ranked_strategies.append(RankedStrategy(
                strategy_id=strategy_id,
                name=metadata.get('name', strategy_id),
                description=metadata.get('description', ''),
                category=metadata.get('category', 'unknown'),
                probability=probability,
                confidence=confidence,
                rank=0  # Will be assigned after sorting
            ))
        
        # Sort by probability (descending)
        ranked_strategies.sort(key=lambda s: s.probability, reverse=True)
        
        # Assign ranks
        for i, strategy in enumerate(ranked_strategies, start=1):
            strategy.rank = i
        
        return ranked_strategies
    
    def _classify_confidence(self, probability: float) -> ConfidenceLevel:
        """
        Classify probability into confidence levels.
        
        THRESHOLDS:
        - >= 0.6: HIGH confidence - strong match
        - 0.4-0.6: MEDIUM confidence - worth exploring
        - < 0.4: LOW confidence - poor match
        """
        if probability >= self.min_high_confidence:
            return ConfidenceLevel.HIGH
        elif probability >= self.threshold:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW
    
    def filter_for_followup(self, 
                           ranked_strategies: List[RankedStrategy]) -> List[RankedStrategy]:
        """
        Filter strategies that warrant follow-up questions.
        
        FILTERING LOGIC:
        1. Must be above threshold (default 0.4)
        2. Limit to max_strategies count (default 3)
        3. Confidence level must be MEDIUM or HIGH
        
        Args:
            ranked_strategies: Output from rank()
        
        Returns:
            Filtered list of strategies to pursue in Step 4
        """
        # Filter by threshold and confidence
        candidates = [
            s for s in ranked_strategies
            if s.probability >= self.threshold and s.should_ask_questions()
        ]
        
        # Limit count
        return candidates[:self.max_strategies]
    
    def categorize(self, 
                   ranked_strategies: List[RankedStrategy]) -> Dict[ConfidenceLevel, List[RankedStrategy]]:
        """
        Group strategies by confidence level.
        
        Useful for UI presentation - show HIGH confidence strategies prominently.
        
        Returns:
            {
                ConfidenceLevel.HIGH: [strategy1, strategy2],
                ConfidenceLevel.MEDIUM: [strategy3],
                ConfidenceLevel.LOW: [strategy4, strategy5, strategy6]
            }
        """
        categorized = {
            ConfidenceLevel.HIGH: [],
            ConfidenceLevel.MEDIUM: [],
            ConfidenceLevel.LOW: []
        }
        
        for strategy in ranked_strategies:
            categorized[strategy.confidence].append(strategy)
        
        return categorized
    
    def get_summary(self, ranked_strategies: List[RankedStrategy]) -> Dict:
        """
        Generate summary statistics for ranked strategies.
        
        Returns:
            {
                'total_strategies': 6,
                'high_confidence': 1,
                'medium_confidence': 2,
                'low_confidence': 3,
                'top_strategy': 'LTCG Tax Harvesting',
                'top_probability': 0.74,
                'strategies_to_pursue': 2
            }
        """
        categorized = self.categorize(ranked_strategies)
        filtered = self.filter_for_followup(ranked_strategies)
        
        return {
            'total_strategies': len(ranked_strategies),
            'high_confidence': len(categorized[ConfidenceLevel.HIGH]),
            'medium_confidence': len(categorized[ConfidenceLevel.MEDIUM]),
            'low_confidence': len(categorized[ConfidenceLevel.LOW]),
            'top_strategy': ranked_strategies[0].name if ranked_strategies else None,
            'top_probability': ranked_strategies[0].probability if ranked_strategies else 0.0,
            'strategies_to_pursue': len(filtered)
        }


def print_ranked_strategies(ranked_strategies: List[RankedStrategy], 
                           show_all: bool = True):
    """
    Pretty print ranked strategies with visual indicators.
    
    Args:
        ranked_strategies: List from ranker.rank()
        show_all: If True, show all strategies. If False, only show those above threshold.
    """
    print("\n" + "="*75)
    print("📊 STEP 3: STRATEGY RANKING & FILTERING")
    print("="*75)
    
    # Group by confidence
    ranker = StrategyRanker()
    categorized = ranker.categorize(ranked_strategies)
    filtered = ranker.filter_for_followup(ranked_strategies)
    
    # Print by confidence level
    for confidence_level in [ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW]:
        strategies = categorized[confidence_level]
        if not strategies and not show_all:
            continue
        
        # Header for each confidence level
        if confidence_level == ConfidenceLevel.HIGH:
            icon = "🟢"
            label = "HIGH CONFIDENCE (≥60%)"
        elif confidence_level == ConfidenceLevel.MEDIUM:
            icon = "🟡"
            label = "MEDIUM CONFIDENCE (40-60%)"
        else:
            icon = "🔴"
            label = "LOW CONFIDENCE (<40%)"
        
        if show_all or strategies:
            print(f"\n{icon} {label}")
            print("-" * 75)
        
        if not strategies:
            if show_all:
                print("  (none)")
            continue
        
        # Print strategies in this category
        for strategy in strategies:
            # Visual probability bar
            bar_length = int(strategy.probability * 20)
            bar = "█" * bar_length + "░" * (20 - bar_length)
            
            # Decision indicator
            decision = "✓ PURSUE" if strategy in filtered else "✗ SKIP"
            
            print(f"\n  #{strategy.rank}. {strategy.name}")
            print(f"      Probability: {strategy.probability:>6.1%}  {bar}  {decision}")
            print(f"      {strategy.description}")
            print(f"      Category: {strategy.category}")
    
    # Summary
    print("\n" + "="*75)
    print("📋 SUMMARY")
    print("="*75)
    
    summary = ranker.get_summary(ranked_strategies)
    print(f"  Total strategies evaluated: {summary['total_strategies']}")
    print(f"  High confidence: {summary['high_confidence']}")
    print(f"  Medium confidence: {summary['medium_confidence']}")
    print(f"  Low confidence: {summary['low_confidence']}")
    print(f"\n  🎯 Top strategy: {summary['top_strategy']} ({summary['top_probability']:.1%})")
    print(f"  📝 Strategies to pursue: {summary['strategies_to_pursue']}")
    
    # List strategies moving to Step 4
    if filtered:
        print("\n" + "="*75)
        print("➡️  MOVING TO STEP 4 (Strategy-Specific Questions)")
        print("="*75)
        for strategy in filtered:
            print(f"  {strategy.rank}. {strategy.name} ({strategy.probability:.1%})")
    else:
        print("\n⚠️  No strategies above threshold - no follow-up questions needed")
    
    print("="*75)


if __name__ == "__main__":
    """Demo: Rank dummy scores"""
    
    print("\n🧪 TESTING STRATEGY RANKER (Step 3)\n")
    
    # Dummy scores from Step 2
    dummy_scores = {
        'ltcg_optimization': 0.74,
        'parent_investment_routing': 0.52,
        'donation_80g': 0.38,
        'huf_creation': 0.15,
        'spouse_income_split': 0.48,
        'senior_parent_insurance': 0.62
    }
    
    # Dummy metadata
    dummy_metadata = [
        {'id': 'ltcg_optimization', 'name': 'LTCG Tax Harvesting', 
         'description': 'Optimize long-term capital gains by utilizing ₹1L exemption',
         'category': 'investment'},
        {'id': 'parent_investment_routing', 'name': 'Parent Investment Routing',
         'description': 'Route investments through parents in lower tax bracket',
         'category': 'family_tax_arbitrage'},
        {'id': 'donation_80g', 'name': '80G Donation Optimization',
         'description': 'Maximize 80G deductions through strategic donations',
         'category': 'deduction'},
        {'id': 'huf_creation', 'name': 'HUF Creation & Tax Savings',
         'description': 'Create Hindu Undivided Family for additional tax benefits',
         'category': 'entity_structuring'},
        {'id': 'spouse_income_split', 'name': 'Spouse Income Splitting',
         'description': 'Split income/investments between spouses for tax optimization',
         'category': 'family_tax_arbitrage'},
        {'id': 'senior_parent_insurance', 'name': 'Senior Parent Insurance Strategy',
         'description': 'Optimize 80D by claiming senior parent insurance',
         'category': 'deduction'}
    ]
    
    print("Input scores from Step 2:")
    for strategy_id, score in dummy_scores.items():
        print(f"  {strategy_id}: {score:.2f}")
    
    # Initialize ranker with custom thresholds
    ranker = StrategyRanker(
        threshold=0.4,          # 40% minimum
        max_strategies=3,       # Top 3 max
        min_high_confidence=0.6 # 60% for HIGH
    )
    
    # Rank strategies
    ranked = ranker.rank(dummy_scores, dummy_metadata)
    
    # Print results
    print_ranked_strategies(ranked, show_all=True)
    
    # Get filtered list for Step 4
    to_pursue = ranker.filter_for_followup(ranked)
    
    print("\n✅ Step 3 complete!")
    print(f"📤 Output: {len(to_pursue)} strategies ready for adaptive questioning (Step 4)")
