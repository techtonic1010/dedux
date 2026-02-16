"""
Recommendation Generator - Step 6: Final Decision & Actionable Output

Takes refined scores from Step 5 and generates human-readable,
actionable recommendations with implementation steps, savings estimates,
risks, and documentation requirements.

This is the "output layer" that converts ML predictions into
CA-quality advisory that users can actually act on.
"""

import json
from pathlib import Path
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime


@dataclass
class StrategyRecommendation:
    """
    Complete recommendation package for a strategy.
    
    This is what gets shown to the user - everything they need to
    understand and implement the strategy.
    """
    strategy_id: str
    name: str
    confidence_score: float
    decision: str
    
    # Core content
    short_description: str
    detailed_explanation: str
    estimated_savings_range: Dict[str, int]
    
    # Implementation guidance
    implementation_steps: List[str]
    requirements: List[str]
    risks_and_warnings: List[str]
    documentation_needed: List[str]
    timeline: str
    complexity: str
    legal_validity: str
    
    # Metadata
    generated_date: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'strategy_id': self.strategy_id,
            'name': self.name,
            'confidence_score': self.confidence_score,
            'decision': self.decision,
            'short_description': self.short_description,
            'detailed_explanation': self.detailed_explanation,
            'estimated_savings': self.estimated_savings_range,
            'implementation_steps': self.implementation_steps,
            'requirements': self.requirements,
            'risks_and_warnings': self.risks_and_warnings,
            'documentation_needed': self.documentation_needed,
            'timeline': self.timeline,
            'complexity': self.complexity,
            'legal_validity': self.legal_validity,
            'generated_date': self.generated_date
        }


class RecommendationGenerator:
    """
    Generates detailed, actionable recommendations from refined scores.
    
    This is the final step - converting ML output into human-readable
    advice that feels like it came from an experienced CA.
    """
    
    def __init__(self, templates_file: str = None):
        """
        Args:
            templates_file: Path to recommendation_templates.json
        """
        if templates_file is None:
            templates_file = Path(__file__).parent / "recommendation_templates.json"
        
        with open(templates_file, 'r') as f:
            # Direct mapping: strategy_id -> template
            self.templates = json.load(f)
    
    def generate(self, refined_scores: List) -> List[StrategyRecommendation]:
        """
        MAIN FUNCTION - Generate recommendations from refined scores.
        
        Args:
            refined_scores: List of RefinedScore objects from Step 5
        
        Returns:
            List of StrategyRecommendation objects for applicable strategies
        
        FILTERING:
        - Only generates recommendations for APPLICABLE or HIGHLY_APPLICABLE strategies
        - Skips MAYBE_APPLICABLE and NOT_APPLICABLE
        """
        recommendations = []
        
        for score in refined_scores:
            # Only recommend if confidence is high enough
            if not score.is_applicable():
                continue
            
            # Get template
            if score.strategy_id not in self.templates:
                continue
            
            template = self.templates[score.strategy_id]
            
            # Build recommendation
            recommendation = StrategyRecommendation(
                strategy_id=score.strategy_id,
                name=template['name'],
                confidence_score=score.refined_score,
                decision=score.decision.value,
                short_description=template['short_description'],
                detailed_explanation=template['detailed_explanation'],
                estimated_savings_range=template['estimated_savings_range'],
                implementation_steps=template['implementation_steps'],
                requirements=template['requirements'],
                risks_and_warnings=template['risks_and_warnings'],
                documentation_needed=template['documentation_needed'],
                timeline=template['timeline'],
                complexity=template['complexity'],
                legal_validity=template['legal_validity'],
                generated_date=datetime.now().strftime("%Y-%m-%d")
            )
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def generate_summary(self, recommendations: List[StrategyRecommendation]) -> Dict:
        """
        Generate executive summary of all recommendations.
        
        Returns:
            {
                'total_recommendations': 2,
                'estimated_total_savings': {'min': 30000, 'max': 130000, 'typical': 65000},
                'complexity_breakdown': {'Low': 1, 'Medium': 0, 'High': 1},
                'action_required': 'Review 2 strategies and implement before March 31'
            }
        """
        if not recommendations:
            return {
                'total_recommendations': 0,
                'estimated_total_savings': {'min': 0, 'max': 0, 'typical': 0},
                'message': 'No strategies recommended. Your current tax planning is optimal.'
            }
        
        # Calculate total savings
        total_min = sum(r.estimated_savings_range['min'] for r in recommendations)
        total_max = sum(r.estimated_savings_range['max'] for r in recommendations)
        total_typical = sum(r.estimated_savings_range['typical'] for r in recommendations)
        
        # Complexity breakdown
        complexity_count = {}
        for r in recommendations:
            complexity_count[r.complexity] = complexity_count.get(r.complexity, 0) + 1
        
        return {
            'total_recommendations': len(recommendations),
            'estimated_total_savings': {
                'min': total_min,
                'max': total_max,
                'typical': total_typical
            },
            'complexity_breakdown': complexity_count,
            'highest_confidence': max(r.confidence_score for r in recommendations),
            'action_required': f"Review {len(recommendations)} {'strategy' if len(recommendations) == 1 else 'strategies'} and implement before March 31"
        }


def print_recommendations(recommendations: List[StrategyRecommendation],
                         show_full_details: bool = True):
    """
    Pretty print recommendations in human-readable format.
    
    This mimics what a CA would provide in a consultation report.
    """
    if not recommendations:
        print("\n" + "="*75)
        print("✅ NO ADDITIONAL STRATEGIES RECOMMENDED")
        print("="*75)
        print("\nYour current tax planning approach is optimal.")
        print("No changes recommended at this time.")
        return
    
    print("\n" + "="*75)
    print("🎯 PERSONALIZED TAX STRATEGY RECOMMENDATIONS")
    print("="*75)
    
    # Executive summary
    generator = RecommendationGenerator()
    summary = generator.generate_summary(recommendations)
    
    print(f"\n📊 EXECUTIVE SUMMARY:")
    print(f"  • Total strategies recommended: {summary['total_recommendations']}")
    print(f"  • Estimated tax savings: ₹{summary['estimated_total_savings']['min']:,} - "
          f"₹{summary['estimated_total_savings']['max']:,}")
    print(f"  • Typical savings: ₹{summary['estimated_total_savings']['typical']:,}")
    print(f"  • {summary['action_required']}")
    
    # Individual recommendations
    for i, rec in enumerate(recommendations, 1):
        print("\n" + "="*75)
        print(f"STRATEGY #{i}: {rec.name}")
        print("="*75)
        
        # Confidence and decision
        confidence_bar = "█" * int(rec.confidence_score * 20) + "░" * (20 - int(rec.confidence_score * 20))
        print(f"\n📊 Confidence Score: {rec.confidence_score:.1%}  {confidence_bar}")
        print(f"✅ Decision: {rec.decision}")
        print(f"⚙️  Complexity: {rec.complexity}")
        print(f"⚖️  Legal Status: {rec.legal_validity}")
        
        # Description
        print(f"\n📝 WHAT IS THIS?")
        print(f"   {rec.short_description}")
        
        if show_full_details:
            print(f"\n💡 HOW IT WORKS:")
            print(f"   {rec.detailed_explanation}")
            
            # Savings
            print(f"\n💰 ESTIMATED TAX SAVINGS:")
            print(f"   Typical: ₹{rec.estimated_savings_range['typical']:,}")
            print(f"   Range: ₹{rec.estimated_savings_range['min']:,} - "
                  f"₹{rec.estimated_savings_range['max']:,}")
            
            # Implementation steps
            print(f"\n📋 IMPLEMENTATION STEPS:")
            for j, step in enumerate(rec.implementation_steps, 1):
                print(f"   {j}. {step}")
            
            # Requirements
            print(f"\n✓ REQUIREMENTS:")
            for req in rec.requirements:
                print(f"   • {req}")
            
            # Risks and warnings
            print(f"\n⚠️  RISKS & WARNINGS:")
            for risk in rec.risks_and_warnings:
                print(f"   {risk}")
            
            # Documentation
            print(f"\n📄 DOCUMENTATION NEEDED:")
            for doc in rec.documentation_needed:
                print(f"   • {doc}")
            
            # Timeline
            print(f"\n⏰ TIMELINE:")
            print(f"   {rec.timeline}")
    
    # Final advice
    print("\n" + "="*75)
    print("📌 NEXT STEPS")
    print("="*75)
    print("""
1. Review each recommended strategy carefully
2. Assess complexity and your comfort level
3. Consult a CA for high-complexity strategies (HUF, parent routing)
4. Implement low-complexity strategies immediately (LTCG, insurance)
5. Keep all documentation organized for ITR filing
6. Set reminders for year-end actions (LTCG harvesting)

⚠️  DISCLAIMER: These are AI-generated recommendations based on your inputs.
   For final implementation, especially for complex strategies, consult a
   qualified Chartered Accountant. Tax laws are complex and change frequently.
""")
    print("="*75)


def generate_pdf_ready_report(recommendations: List[StrategyRecommendation]) -> Dict:
    """
    Generate structured data suitable for PDF report generation.
    
    Returns:
        Dictionary that can be passed to PDF generation library
    """
    generator = RecommendationGenerator()
    summary = generator.generate_summary(recommendations)
    
    return {
        'report_title': 'Personalized Tax Strategy Recommendations',
        'generated_date': datetime.now().strftime("%B %d, %Y"),
        'summary': summary,
        'recommendations': [r.to_dict() for r in recommendations],
        'disclaimer': (
            'These recommendations are generated by AI based on your inputs. '
            'Tax laws are complex and subject to interpretation. For implementation, '
            'especially of high-complexity strategies, consult a qualified Chartered '
            'Accountant. The authors assume no liability for actions taken based on '
            'these recommendations.'
        )
    }


if __name__ == "__main__":
    """Demo: Generate recommendations from sample refined scores"""
    
    print("\n🧪 TESTING RECOMMENDATION GENERATOR (Step 6)\n")
    
    # Simulate refined scores from Step 5
    # Import here to avoid circular dependency
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    
    from strategy_refiner import RefinedScore, ApplicabilityDecision
    
    # Sample refined scores
    sample_scores = [
        RefinedScore(
            strategy_id='ltcg_optimization',
            strategy_name='LTCG Tax Harvesting',
            initial_score=0.74,
            refined_score=0.89,
            score_change=0.15,
            decision=ApplicabilityDecision.HIGHLY_APPLICABLE
        ),
        RefinedScore(
            strategy_id='senior_parent_insurance',
            strategy_name='Senior Parent Insurance Strategy',
            initial_score=0.62,
            refined_score=0.71,
            score_change=0.09,
            decision=ApplicabilityDecision.APPLICABLE
        ),
        RefinedScore(
            strategy_id='parent_investment_routing',
            strategy_name='Parent Investment Routing',
            initial_score=0.52,
            refined_score=0.38,
            score_change=-0.14,
            decision=ApplicabilityDecision.NOT_APPLICABLE
        )
    ]
    
    print("Input from Step 5 (3 refined scores):")
    for score in sample_scores:
        print(f"  • {score.strategy_name}: {score.initial_score:.1%} → "
              f"{score.refined_score:.1%} ({score.decision.value})")
    
    # Generate recommendations
    generator = RecommendationGenerator()
    recommendations = generator.generate(sample_scores)
    
    print(f"\n✅ Generated {len(recommendations)} recommendations")
    print("   (Filtered out NOT_APPLICABLE strategies)")
    
    # Print full recommendations
    print_recommendations(recommendations, show_full_details=True)
    
    # Generate PDF-ready data
    pdf_data = generate_pdf_ready_report(recommendations)
    print("\n📄 PDF-ready report data generated")
    print(f"   Fields: {list(pdf_data.keys())}")
    
    print("\n✅ Step 6 complete!")
    print("\n🎉 ALL 6 STEPS COMPLETE - Full CA-style advisory system ready!")
