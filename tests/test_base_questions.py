#!/usr/bin/env python3
"""
Test script for base questions phase
Run: python3 test_base_questions.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from advisory.feature_builder import FeatureBuilder, print_feature_dict


def test_interactive():
    """Test interactive question mode"""
    print("\n🧪 TEST MODE: Interactive Base Questions\n")
    
    builder = FeatureBuilder()
    features = builder.ask_questions_interactive()
    print_feature_dict(features)
    
    print("\n" + "="*60)
    print("✅ SUCCESS: Feature dictionary built")
    print("="*60)
    print("\nNext steps:")
    print("  1. Add income data features (GTI, taxable income)")
    print("  2. Pass to ML models for strategy scoring")
    print("  3. Rank strategies by probability")


def test_api_mode():
    """Test building features from pre-collected answers (API mode)"""
    print("\n🧪 TEST MODE: API-style Feature Building\n")
    
    # Simulate API input
    answers = {
        "equity_holdings": True,
        "donations": False,
        "adult_children": False,
        "parents_exist": True,
        "parents_income": 0,  # < 2.5L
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
    
    print("Input answers (API payload):")
    for k, v in answers.items():
        print(f"  {k}: {v}")
    
    builder = FeatureBuilder()
    features = builder.build_from_dict(answers)
    
    # Add mock income data
    mock_income = {
        "gross_total_income": 1200000,
        "total_deductions": 150000,
        "taxable_income": 1050000
    }
    features = builder.add_income_features(features, mock_income)
    
    print_feature_dict(features)
    
    print("\n✅ SUCCESS: Features built from API payload")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("BASE QUESTIONS PHASE - Test Suite")
    print("="*60)
    print("\nChoose test mode:")
    print("  1. Interactive (ask questions in terminal)")
    print("  2. API mode (use pre-defined answers)")
    
    choice = input("\nSelect (1/2): ").strip()
    
    if choice == "1":
        test_interactive()
    elif choice == "2":
        test_api_mode()
    else:
        print("Invalid choice")
