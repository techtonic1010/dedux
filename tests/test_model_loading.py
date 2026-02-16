#!/usr/bin/env python3
"""
Test script to verify all 17 models load successfully from updated registry
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from advisory.strategy_scorer import StrategyScorer
import json

def test_model_loading():
    """Test that all 17 models load successfully"""
    
    print("=" * 70)
    print("TESTING MODEL LOADING FROM UPDATED REGISTRY")
    print("=" * 70)
    print()
    
    # Load registry
    registry_path = "backend/advisory/strategy_registry.json"
    with open(registry_path, 'r') as f:
        registry = json.load(f)
    
    print(f"✓ Registry loaded: {len(registry['strategies'])} strategies found")
    print()
    
    # Initialize scorer
    try:
        scorer = StrategyScorer(registry_file=registry_path)
        print(f"✓ StrategyScorer initialized successfully")
        print()
    except Exception as e:
        print(f"✗ Failed to initialize StrategyScorer: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test each model
    print("VERIFYING ALL MODELS:")
    print("-" * 70)
    
    all_success = True
    for strategy in registry['strategies']:
        strategy_id = strategy['id']
        model_file = strategy['model_file']
        name = strategy['name']
        category = strategy['category']
        
        # Check if model is in loaded models
        if strategy_id in scorer.models:
            status = "✓ LOADED"
            model_type = type(scorer.models[strategy_id]).__name__
        else:
            status = "✗ FAILED"
            model_type = "N/A"
            all_success = False
        
        print(f"{status:12} | {strategy_id:25} | {category:20}")
        print(f"             | Model: {model_file}")
        print(f"             | Name: {name}")
        if model_type != "N/A":
            print(f"             | Type: {model_type}")
        print()
    
    print("-" * 70)
    print()
    
    if all_success:
        print("✓ ALL 17 MODELS LOADED SUCCESSFULLY!")
        print()
        
        # Test scoring with minimal features
        print("=" * 70)
        print("TESTING SCORING WITH MINIMAL FEATURES")
        print("=" * 70)
        print()
        
        minimal_features = {
            'age': 35,
            'income': 1500000,
            'has_house': 1,
            'has_parents': 1,
            'equity_holdings': 500000
        }
        
        print("Test features:")
        for k, v in minimal_features.items():
            print(f"  {k}: {v}")
        print()
        
        try:
            scores = scorer.score_all_strategies(minimal_features)
            print(f"✓ Scored {len(scores)} strategies successfully")
            print()
            
            # Show top 5 scores
            sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            print("Top 5 strategies by score:")
            print("-" * 70)
            for strategy_id, score in sorted_scores[:5]:
                strategy = next(s for s in registry['strategies'] if s['id'] == strategy_id)
                print(f"{score:.3f} | {strategy['name']}")
                print(f"       | Category: {strategy['category']}")
                print()
            
            print("=" * 70)
            print("✓ ALL TESTS PASSED - MODELS SUCCESSFULLY CONNECTED!")
            print("=" * 70)
            return True
            
        except Exception as e:
            print(f"✗ Scoring failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        print("✗ SOME MODELS FAILED TO LOAD")
        return False

if __name__ == "__main__":
    success = test_model_loading()
    sys.exit(0 if success else 1)
