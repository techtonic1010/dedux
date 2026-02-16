"""
Base Question Phase - Feature Dictionary Builder

Collects high-level user facts and converts them into a shared feature dictionary.
This feature dict will later be used by all ML strategy models.
"""

import json
from pathlib import Path
from typing import Dict, Any, List


class FeatureBuilder:
    """Builds feature dictionary from base questions"""
    
    def __init__(self, questions_file: str = None):
        """
        Args:
            questions_file: Path to base_questions.json
        """
        if questions_file is None:
            questions_file = Path(__file__).parent / "base_questions.json"
        
        with open(questions_file, 'r') as f:
            config = json.load(f)
            self.questions = config['questions']
    
    def ask_questions_interactive(self) -> Dict[str, Any]:
        """
        Ask questions interactively (CLI mode)
        Returns feature dictionary
        """
        answers = {}
        features = {}
        
        print("\n" + "="*60)
        print("📋 BASE QUESTIONS - High-level Profile")
        print("="*60)
        print("(Answer these once - used to score all strategies)\n")
        
        for q in self.questions:
            # Skip conditional questions if condition not met
            if 'conditional' in q:
                condition_key = q['conditional']
                if not answers.get(condition_key, False):
                    # Set default value for skipped questions
                    features[q['feature_name']] = 0
                    continue
            
            # Ask the question
            answer = self._ask_question(q)
            answers[q['id']] = answer
            
            # Convert to feature
            feature_value = self._convert_to_feature(q, answer)
            features[q['feature_name']] = feature_value
        
        return features
    
    def _ask_question(self, question: Dict) -> Any:
        """Ask a single question and get response"""
        q_type = question['type']
        text = question['text']
        
        if q_type == 'boolean':
            while True:
                response = input(f"{text} (yes/no): ").strip().lower()
                if response in ['yes', 'y', '1', 'true']:
                    return True
                elif response in ['no', 'n', '0', 'false']:
                    return False
                print("Please answer yes or no")
        
        elif q_type == 'range':
            print(f"\n{text}")
            for i, option in enumerate(question['options'], 1):
                print(f"  {i}. {option['label']}")
            
            while True:
                try:
                    choice = int(input("Select option (number): ").strip())
                    if 1 <= choice <= len(question['options']):
                        return question['options'][choice - 1]['value']
                    print(f"Please select 1-{len(question['options'])}")
                except ValueError:
                    print("Please enter a number")
        
        return None
    
    def _convert_to_feature(self, question: Dict, answer: Any) -> int:
        """Convert answer to numeric feature (0 or 1 or range value)"""
        if question['type'] == 'boolean':
            return 1 if answer else 0
        elif question['type'] == 'range':
            return answer
        return 0
    
    def build_from_dict(self, answers: Dict[str, Any]) -> Dict[str, int]:
        """
        Build feature dict from pre-collected answers (API mode)
        
        Args:
            answers: Dict with question IDs as keys
            
        Returns:
            Feature dictionary
        """
        features = {}
        
        for q in self.questions:
            q_id = q['id']
            feature_name = q['feature_name']
            
            # Check if question should be skipped
            if 'conditional' in q:
                condition_key = q['conditional']
                if not answers.get(condition_key, False):
                    features[feature_name] = 0
                    continue
            
            # Get answer and convert to feature
            answer = answers.get(q_id, False if q['type'] == 'boolean' else 0)
            features[feature_name] = self._convert_to_feature(q, answer)
        
        return features
    
    def add_income_features(self, features: Dict, income_data: Dict) -> Dict:
        """
        Add derived features from income data
        
        Args:
            features: Existing feature dict
            income_data: Result from tax engine (GTI, deductions, etc.)
        
        Returns:
            Enhanced feature dict
        """
        features['gross_total_income'] = income_data.get('gross_total_income', 0)
        features['total_deductions'] = income_data.get('total_deductions', 0)
        features['taxable_income'] = income_data.get('taxable_income', 0)
        
        # Tax bracket encoding (useful for many strategies)
        taxable = features['taxable_income']
        if taxable <= 250000:
            features['tax_bracket'] = 0
        elif taxable <= 500000:
            features['tax_bracket'] = 1
        elif taxable <= 1000000:
            features['tax_bracket'] = 2
        else:
            features['tax_bracket'] = 3
        
        return features


def print_feature_dict(features: Dict[str, int]):
    """Pretty print the feature dictionary"""
    print("\n" + "="*60)
    print("🔍 FEATURE DICTIONARY BUILT")
    print("="*60)
    print("(This will be passed to all strategy models)\n")
    
    for key, value in features.items():
        print(f"  {key:30s} = {value}")
    
    print("\n" + "="*60)
    print(f"Total features: {len(features)}")
    print("="*60)


if __name__ == "__main__":
    # Demo mode
    builder = FeatureBuilder()
    features = builder.ask_questions_interactive()
    print_feature_dict(features)
    
    print("\n✅ Base question phase complete!")
    print("💾 Feature dict ready for ML scoring (next phase)")
