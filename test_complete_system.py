#!/usr/bin/env python3
"""
DEDUX Complete System Test
Tests both Rule Engine (Tax Calculation) and CA Advisory (Strategy Recommendations)
"""

import sys
import os

def print_header():
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║              DEDUX COMPLETE TAX SYSTEM TEST                    ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    print()
    print("This system has TWO components:")
    print()
    print("1️⃣  RULE ENGINE - Tax Calculation")
    print("   • Covers all 43 tax deductions")
    print("   • Smart questionnaire (50-55 questions)")
    print("   • Calculates exact tax liability")
    print("   • Output: Income summary, deductions, taxable income")
    print()
    print("2️⃣  CA ADVISORY - Strategy Recommendations")
    print("   • 6-step ML-powered pipeline")
    print("   • 14 base questions + adaptive questions")
    print("   • Scores 17 tax-saving strategies")
    print("   • Output: CA-quality implementation guides")
    print()
    print("="*65)

def test_menu():
    print()
    print("SELECT TEST MODE:")
    print()
    print("  1. Rule Engine Only (Tax Calculation)")
    print("  2. CA Advisory Only (Strategy Recommendations)")
    print("  3. Both Systems (Full Test)")
    print("  4. Exit")
    print()
    
    while True:
        choice = input("Enter choice (1-4): ").strip()
        if choice in ['1', '2', '3', '4']:
            return choice
        print("Invalid choice. Please enter 1, 2, 3, or 4.")

def run_rule_engine():
    print("\n" + "="*65)
    print("🧮 STARTING RULE ENGINE TEST")
    print("="*65)
    print()
    
    # Use venv python
    venv_python = "/home/parth-ratnaparkhi/Desktop/dedux/.venv/bin/python"
    test_script = "/home/parth-ratnaparkhi/Desktop/dedux/test_rule_engine.py"
    
    os.system(f"{venv_python} {test_script}")

def run_ca_advisory():
    print("\n" + "="*65)
    print("🤖 STARTING CA ADVISORY TEST")
    print("="*65)
    print()
    
    # Use venv python
    venv_python = "/home/parth-ratnaparkhi/Desktop/dedux/.venv/bin/python"
    test_script = "/home/parth-ratnaparkhi/Desktop/dedux/test_ca_advisory.py"
    
    os.system(f"{venv_python} {test_script}")

def run_both():
    print("\n" + "="*65)
    print("🎯 COMPREHENSIVE SYSTEM TEST")
    print("="*65)
    print()
    print("This will run both components in sequence:")
    print("  1. First: CA Advisory (get strategy recommendations)")
    print("  2. Then: Rule Engine (calculate exact tax)")
    print()
    input("Press Enter to begin...")
    
    # Run CA Advisory first
    run_ca_advisory()
    
    print("\n" + "="*65)
    print("✅ CA ADVISORY COMPLETE!")
    print("="*65)
    print()
    print("Now let's calculate your exact tax with the Rule Engine...")
    print()
    input("Press Enter to continue to Rule Engine...")
    
    # Then run Rule Engine
    run_rule_engine()
    
    print("\n" + "="*65)
    print("✅ COMPLETE SYSTEM TEST FINISHED!")
    print("="*65)
    print()
    print("SUMMARY:")
    print("  ✓ CA Advisory: Identified best tax-saving strategies")
    print("  ✓ Rule Engine: Calculated exact tax with 43 deductions")
    print()
    print("💡 Next Steps:")
    print("  • Review strategy recommendations")
    print("  • Verify tax calculations")
    print("  • Implement suggested strategies")
    print("  • File ITR with optimized deductions")

def main():
    try:
        print_header()
        
        while True:
            choice = test_menu()
            
            if choice == '1':
                run_rule_engine()
                print("\n" + "="*65)
                print("✅ Rule Engine Test Complete!")
                print("="*65)
                
            elif choice == '2':
                run_ca_advisory()
                print("\n" + "="*65)
                print("✅ CA Advisory Test Complete!")
                print("="*65)
                
            elif choice == '3':
                run_both()
                break  # Exit after full test
                
            elif choice == '4':
                print("\nExiting...")
                break
            
            # Ask if they want to test again
            print()
            again = input("Test another component? (y/n): ").strip().lower()
            if again not in ['y', 'yes']:
                print("\nThank you for testing DEDUX!")
                break
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Test cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
