"""
Adaptive Questioner - Step 4: Strategy-Specific Questions

Asks targeted follow-up questions ONLY for promising strategies
identified in Step 3. Updates the feature dictionary with detailed
information needed for final scoring in Step 5.

KEY BEHAVIOR:
- Only strategies above threshold get questions (typically 2-3 strategies)
- Questions are specific to each strategy
- Updates existing feature dict from Step 1
- User only answers 5-10 additional questions (not 50+)
- Feels intelligent and adaptive, not exhaustive
"""

import json
from pathlib import Path
from typing import Dict, List, Any


class AdaptiveQuestioner:
    """
    Asks strategy-specific questions for filtered strategies.
    
    This is the "adaptive" part - we don't ask about LTCG details
    unless LTCG strategy scored high in Step 2/3.
    """
    
    def __init__(self, questions_file: str = None):
        """
        Args:
            questions_file: Path to strategy_specific_questions.json
        """
        if questions_file is None:
            questions_file = Path(__file__).parent / "strategy_specific_questions.json"
        
        with open(questions_file, 'r') as f:
            # Direct mapping: strategy_id -> {name, questions}
            self.strategy_questions = json.load(f)
    
    def ask_for_strategies(self, 
                          strategy_ids: List[str], 
                          existing_features: Dict[str, int]) -> Dict[str, int]:
        """
        MAIN FUNCTION - Ask questions for filtered strategies (interactive mode)
        
        Args:
            strategy_ids: List of strategy IDs from Step 3 filter
                         Example: ['ltcg_optimization', 'parent_investment_routing']
            existing_features: Feature dict from Step 1 (base questions)
        
        Returns:
            Updated feature dictionary with strategy-specific answers
        
        FLOW:
        1. For each strategy in list
        2. Show strategy name and context
        3. Ask its specific questions
        4. Update feature dict
        5. Return enhanced feature dict
        
        USER EXPERIENCE:
        - "Based on your profile, let's explore 2 strategies..."
        - "Strategy 1: LTCG Tax Harvesting (5 questions)"
        - [asks 5 questions]
        - "Strategy 2: Parent Investment Routing (5 questions)"
        - [asks 5 questions]
        - Total: 10 questions instead of 50+
        """
        features = existing_features.copy()
        
        if not strategy_ids:
            print("\n✅ No strategies to explore - your profile is optimal as-is!")
            return features
        
        print("\n" + "="*70)
        print("🎯 ADAPTIVE STRATEGY EXPLORATION")
        print("="*70)
        print(f"\nBased on your profile, let's explore {len(strategy_ids)} promising")
        print("tax-saving strategies with a few targeted questions.\n")
        
        for i, strategy_id in enumerate(strategy_ids, 1):
            if strategy_id not in self.strategy_questions:
                print(f"⚠️  No questions defined for {strategy_id} (skipping)")
                continue
            
            strategy_config = self.strategy_questions[strategy_id]
            strategy_name = strategy_config['name']
            questions = strategy_config['questions']
            
            # Strategy header
            print("─" * 70)
            print(f"📋 STRATEGY {i}/{len(strategy_ids)}: {strategy_name}")
            print("─" * 70)
            print(f"({len(questions)} questions)\n")
            
            # Ask questions for this strategy
            answers = self._ask_strategy_questions(questions, features)
            
            # Update features
            features.update(answers)
            
            print(f"\n✅ {strategy_name} - Questions complete\n")
        
        print("="*70)
        print("✅ ALL STRATEGY QUESTIONS COMPLETE")
        print("="*70)
        
        return features
    
    def _ask_strategy_questions(self, 
                               questions: List[Dict], 
                               current_features: Dict) -> Dict[str, int]:
        """
        Ask questions for a single strategy.
        
        Args:
            questions: List of question configs for this strategy
            current_features: Current feature dict (for conditional logic)
        
        Returns:
            Dict of new features from this strategy's answers
        """
        answers = {}
        
        for q in questions:
            # Check conditional logic
            if 'conditional' in q:
                condition_key = q['conditional']
                # Look up condition in answered questions for this strategy
                if not answers.get(condition_key, False):
                    # Condition not met, skip question and set default
                    answers[q['feature_name']] = 0
                    continue
            
            # Ask the question
            answer = self._ask_question(q)
            
            # Store both raw answer and feature value
            answers[q['id']] = answer
            
            # Convert to feature
            feature_value = self._convert_to_feature(q, answer)
            answers[q['feature_name']] = feature_value
        
        return answers
    
    def _ask_question(self, question: Dict) -> Any:
        """
        Ask a single question and get response.
        
        Same logic as base questions in Step 1.
        """
        q_type = question['type']
        text = question['text']
        
        if q_type == 'boolean':
            while True:
                response = input(f"  {text} (yes/no): ").strip().lower()
                if response in ['yes', 'y', '1', 'true']:
                    return True
                elif response in ['no', 'n', '0', 'false']:
                    return False
                print("  Please answer yes or no")
        
        elif q_type == 'range':
            print(f"\n  {text}")
            for i, option in enumerate(question['options'], 1):
                print(f"    {i}. {option['label']}")
            
            while True:
                try:
                    choice = int(input("  Select option (number): ").strip())
                    if 1 <= choice <= len(question['options']):
                        return question['options'][choice - 1]['value']
                    print(f"  Please select 1-{len(question['options'])}")
                except ValueError:
                    print("  Please enter a number")
        
        return None
    
    def _convert_to_feature(self, question: Dict, answer: Any) -> int:
        """Convert answer to numeric feature"""
        if question['type'] == 'boolean':
            return 1 if answer else 0
        elif question['type'] == 'range':
            return answer
        return 0
    
    def build_from_dict(self, 
                       strategy_ids: List[str], 
                       answers: Dict[str, Any],
                       existing_features: Dict[str, int]) -> Dict[str, int]:
        """
        Build updated features from pre-collected answers (API mode).
        
        Args:
            strategy_ids: Strategies to process
            answers: Dict with question IDs as keys
                    Example: {'ltcg_near_threshold': True, 'willing_to_sell_rebuy': False}
            existing_features: Feature dict from Step 1
        
        Returns:
            Updated feature dictionary
        """
        features = existing_features.copy()
        
        for strategy_id in strategy_ids:
            if strategy_id not in self.strategy_questions:
                continue
            
            strategy_config = self.strategy_questions[strategy_id]
            questions = strategy_config['questions']
            
            for q in questions:
                q_id = q['id']
                feature_name = q['feature_name']
                
                # Check conditional
                if 'conditional' in q:
                    condition_key = q['conditional']
                    if not answers.get(condition_key, False):
                        features[feature_name] = 0
                        continue
                
                # Get answer and convert
                answer = answers.get(q_id, False if q['type'] == 'boolean' else 0)
                features[feature_name] = self._convert_to_feature(q, answer)
        
        return features
    
    def get_questions(self, strategy_ids: List[str]) -> Dict[str, List[Dict]]:
        """
        Get questions for specified strategies (API mode - no user interaction).
        
        Args:
            strategy_ids: List of strategy IDs to get questions for
        
        Returns:
            Dictionary mapping strategy_id -> list of questions
            {
                "ltcg_optimization": [
                    {"id": "ltcg_amount", "text": "...", "type": "range", "options": [...]},
                    ...
                ],
                "huf_creation": [...]
            }
        """
        questions_dict = {}
        
        for strategy_id in strategy_ids:
            if strategy_id in self.strategy_questions:
                strategy_config = self.strategy_questions[strategy_id]
                questions_dict[strategy_id] = strategy_config['questions']
            else:
                # Return empty list if strategy not found
                questions_dict[strategy_id] = []
        
        return questions_dict
    
    def get_question_count(self, strategy_ids: List[str]) -> int:
        """
        Calculate total questions that will be asked.
        
        Useful for showing progress: "5 of 12 questions answered"
        """
        total = 0
        for strategy_id in strategy_ids:
            if strategy_id in self.strategy_questions:
                total += len(self.strategy_questions[strategy_id]['questions'])
        return total


def print_feature_updates(old_features: Dict[str, int], 
                         new_features: Dict[str, int]):
    """
    Show what features were added in Step 4.
    """
    print("\n" + "="*70)
    print("🔍 FEATURE DICTIONARY UPDATES (Step 4)")
    print("="*70)
    
    # Find new features
    new_keys = set(new_features.keys()) - set(old_features.keys())
    
    if not new_keys:
        print("(No new features added)")
        return
    
    print(f"\nAdded {len(new_keys)} strategy-specific features:\n")
    
    for key in sorted(new_keys):
        value = new_features[key]
        print(f"  {key:40s} = {value}")
    
    print("\n" + "="*70)
    print(f"Total features: {len(old_features)} → {len(new_features)}")
    print("="*70)


if __name__ == "__main__":
    """Demo: Interactive adaptive questioning"""
    
    print("\n🧪 TESTING ADAPTIVE QUESTIONER (Step 4)\n")
    
    # Simulate features from Step 1
    base_features = {
        'has_equity_holdings': 1,
        'has_parents': 1,
        'parents_income_bracket': 0,
        'is_married': 1,
        'spouse_has_income': 0,
        'tax_bracket': 2
    }
    
    print("Starting with base features from Step 1:")
    for k, v in base_features.items():
        print(f"  {k}: {v}")
    
    # Simulate filtered strategies from Step 3
    filtered_strategies = ['ltcg_optimization', 'parent_investment_routing']
    
    print(f"\n🎯 Step 3 identified {len(filtered_strategies)} promising strategies:")
    for s in filtered_strategies:
        print(f"  - {s}")
    
    # Ask adaptive questions
    questioner = AdaptiveQuestioner()
    
    print(f"\n📊 This will ask ~{questioner.get_question_count(filtered_strategies)} questions")
    print("(Instead of 50+ if we asked about ALL strategies)\n")
    
    input("Press Enter to start adaptive questioning...")
    
    updated_features = questioner.ask_for_strategies(
        filtered_strategies,
        base_features
    )
    
    # Show updates
    print_feature_updates(base_features, updated_features)
    
    print("\n✅ Step 4 complete!")
    print("📤 Updated feature dict ready for re-scoring (Step 5)")
