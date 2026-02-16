"""
Interactive Rule Engine Tester
Tests tax deduction calculations with user-provided data
"""
import json
from backend.tax_engine.rules.engine import run_rules


def ask_yes_no(question):
    """Helper to ask yes/no questions"""
    response = input(f"{question} (y/n): ").lower()
    return response == 'y'

def ask_amount(question, default="0"):
    """Helper to ask amount questions"""
    return float(input(f"{question} (₹): ") or default)


def get_user_input():
    """Collect user input with smart skip logic - covers ALL 43 deductions"""
    print("\n=== DEDUX TAX RULE ENGINE TESTER (All 43 Deductions) ===\n")
    
    data = {}
    
    # ========== SECTION 1: BASIC INFORMATION (Always Ask) ==========
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 1: BASIC INFORMATION                              ║")
    print("╚════════════════════════════════════════════════════════════╝")
    data["age"] = int(input("Age: ") or "30")
    data["financial_year"] = input("Financial Year (2024-25): ") or "2024-25"
    
    # ========== SECTION 2: SALARY INCOME (Always Ask) ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 2: SALARY INCOME                                  ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    salary = {}
    salary["basic_salary"] = ask_amount("Basic Salary", "600000")
    
    # HRA (1 parent → 1 follow-up)
    if ask_yes_no("Do you receive HRA (House Rent Allowance)?"):
        salary["hra_received"] = ask_amount("HRA Received")
    else:
        salary["hra_received"] = 0
    
    salary["special_allowance"] = ask_amount("Special Allowance")
    salary["transport_allowance"] = ask_amount("Transport Allowance")
    salary["other_allowances"] = ask_amount("Other Allowances")
    salary["bonus"] = ask_amount("Bonus")
    salary["incentives"] = ask_amount("Incentives")
    salary["arrears"] = 0
    
    # Employer contributions
    salary["employer_epf"] = ask_amount("Employer EPF Contribution")
    salary["employer_nps"] = ask_amount("Employer NPS Contribution")
    salary["perquisites"] = 0
    salary["professional_tax_paid"] = ask_amount("Professional Tax Paid")
    
    data["salary"] = salary
    
    # ========== SECTION 3: 80C DEDUCTIONS (Individual questions) ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 3: 80C INVESTMENTS (Max ₹1.5L)                   ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    deductions = {}
    
    # EPF
    deductions["epf_employee"] = ask_amount("Employee EPF Contribution")
    
    # PPF
    if ask_yes_no("Do you have a PPF account?"):
        deductions["ppf"] = ask_amount("PPF Contribution this year")
    else:
        deductions["ppf"] = 0
    
    # LIC
    if ask_yes_no("Do you have LIC policies?"):
        deductions["lic_premium"] = ask_amount("Total LIC Premium paid")
    else:
        deductions["lic_premium"] = 0
    
    # ELSS
    if ask_yes_no("Did you invest in ELSS/Tax-saver mutual funds?"):
        deductions["elss_investment"] = ask_amount("ELSS Investment")
    else:
        deductions["elss_investment"] = 0
    
    # NSC
    if ask_yes_no("Did you invest in NSC (National Savings Certificate)?"):
        deductions["nsc"] = ask_amount("NSC Investment")
    else:
        deductions["nsc"] = 0
    
    # Sukanya Samriddhi
    if ask_yes_no("Do you have Sukanya Samriddhi account (girl child)?"):
        deductions["sukanya_samriddhi"] = ask_amount("Sukanya Samriddhi Contribution")
    else:
        deductions["sukanya_samriddhi"] = 0
    
    # Tuition Fees
    if ask_yes_no("Do you pay tuition fees for children?"):
        deductions["tuition_fees"] = ask_amount("Tuition Fees (max 2 children)")
    else:
        deductions["tuition_fees"] = 0
    
    # Home Loan Principal
    if ask_yes_no("Do you have a home loan?"):
        deductions["home_loan_principal"] = ask_amount("Home Loan Principal Repayment")
    else:
        deductions["home_loan_principal"] = 0
    
    # Pension Plan 80CCC
    if ask_yes_no("Do you have pension plan contributions (80CCC)?"):
        deductions["pension_plan_80ccc"] = ask_amount("Pension Plan Premium")
    else:
        deductions["pension_plan_80ccc"] = 0
    
    # NPS under 80CCD(1) - part of 80C
    if ask_yes_no("Do you contribute to NPS (under 80C)?"):
        deductions["nps_80ccd1"] = ask_amount("Employee NPS (80CCD(1))")
    else:
        deductions["nps_80ccd1"] = 0
    
    # ========== SECTION 4: NPS EXTRA 80CCD(1B) ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 4: NPS ADDITIONAL DEDUCTION (80CCD(1B))          ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    if ask_yes_no("Do you contribute EXTRA ₹50k to NPS (80CCD(1B))?"):
        deductions["nps_80ccd1b"] = ask_amount("Additional NPS 80CCD(1B)", "50000")
    else:
        deductions["nps_80ccd1b"] = 0
    
    # ========== SECTION 5: HEALTH INSURANCE 80D ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 5: HEALTH INSURANCE (80D)                         ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    if ask_yes_no("Do you have health insurance for self/family?"):
        deductions["health_insurance_self"] = ask_amount("Health Insurance Premium - Self/Family")
    else:
        deductions["health_insurance_self"] = 0
    
    if ask_yes_no("Do you have health insurance for parents?"):
        deductions["health_insurance_parents"] = ask_amount("Health Insurance Premium - Parents")
    else:
        deductions["health_insurance_parents"] = 0
    
    # ========== SECTION 6: OTHER CHAPTER VI-A DEDUCTIONS ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 6: OTHER DEDUCTIONS                               ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # 80E - Education Loan Interest
    if ask_yes_no("Do you have an education loan?"):
        deductions["education_loan_interest"] = ask_amount("Education Loan Interest Paid")
    else:
        deductions["education_loan_interest"] = 0
    
    # 80G - Donations
    if ask_yes_no("Did you make charitable donations (80G)?"):
        deductions["donation_80g"] = ask_amount("Total 80G Donations")
    else:
        deductions["donation_80g"] = 0
    
    # 80GG - Rent Paid (when no HRA)
    if salary["hra_received"] == 0:
        if ask_yes_no("Do you pay rent (claim 80GG - no HRA)?"):
            deductions["rent_paid_80gg"] = ask_amount("Annual Rent Paid")
        else:
            deductions["rent_paid_80gg"] = 0
    else:
        deductions["rent_paid_80gg"] = 0
    
    # 80GGC - Political Donations
    if ask_yes_no("Did you donate to political parties (80GGC)?"):
        deductions["political_donation_80ggc"] = ask_amount("Political Donations")
    else:
        deductions["political_donation_80ggc"] = 0
    
    # 80EE - First Time Home Buyer Interest
    if deductions.get("home_loan_principal", 0) > 0:
        if ask_yes_no("Is this your first home (80EE eligible)?"):
            deductions["home_loan_interest_80ee"] = ask_amount("Additional Interest for 80EE")
        else:
            deductions["home_loan_interest_80ee"] = 0
    else:
        deductions["home_loan_interest_80ee"] = 0
    
    # 80EEA - Affordable Housing Interest
    if deductions.get("home_loan_principal", 0) > 0:
        if ask_yes_no("Is this affordable housing (80EEA)?"):
            deductions["affordable_housing_interest"] = ask_amount("Interest for 80EEA")
        else:
            deductions["affordable_housing_interest"] = 0
    else:
        deductions["affordable_housing_interest"] = 0
    
    # 80EEB - Electric Vehicle Loan Interest
    if ask_yes_no("Do you have an electric vehicle loan (80EEB)?"):
        deductions["ev_loan_interest"] = ask_amount("EV Loan Interest")
    else:
        deductions["ev_loan_interest"] = 0
    
    # 80U - Disability
    if ask_yes_no("Do you have a disability certificate (80U)?"):
        deductions["disability_80u"] = ask_amount("80U Deduction (40k/80k/125k)")
    else:
        deductions["disability_80u"] = 0
    
    # 80DD - Dependent with Disability
    if ask_yes_no("Do you have a dependent with disability (80DD)?"):
        deductions["dependent_disability_80dd"] = ask_amount("80DD Deduction")
    else:
        deductions["dependent_disability_80dd"] = 0
    
    # 80DDB - Medical Treatment for specified diseases
    if ask_yes_no("Medical expenses for specified diseases (80DDB)?"):
        deductions["medical_treatment_80ddb"] = ask_amount("80DDB Medical Expenses")
    else:
        deductions["medical_treatment_80ddb"] = 0
    
    data["deductions"] = deductions
    
    # ========== SECTION 7: HOUSE PROPERTY INCOME ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 7: HOUSE PROPERTY INCOME                          ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    if ask_yes_no("Do you own house property (self-occupied or rented)?"):
        house_property = {}
        house_property["annual_rent_received"] = ask_amount("Annual Rent Received (0 if self-occupied)")
        house_property["property_tax_paid"] = ask_amount("Property Tax Paid")
        
        if ask_yes_no("Do you have home loan interest?"):
            house_property["home_loan_interest"] = ask_amount("Home Loan Interest (Section 24)")
        else:
            house_property["home_loan_interest"] = 0
        
        data["house_property"] = house_property
    else:
        data["house_property"] = {
            "annual_rent_received": 0,
            "property_tax_paid": 0,
            "home_loan_interest": 0
        }
    
    # ========== SECTION 8: CAPITAL GAINS ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 8: CAPITAL GAINS                                  ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    capital_gains = {}
    
    if ask_yes_no("Did you sell equity/stocks this year?"):
        capital_gains["stcg_equity"] = ask_amount("Short-Term Capital Gains (Equity)")
        capital_gains["ltcg_equity"] = ask_amount("Long-Term Capital Gains (Equity)")
    else:
        capital_gains["stcg_equity"] = 0
        capital_gains["ltcg_equity"] = 0
    
    if ask_yes_no("Did you sell non-equity assets (debt MF/property)?"):
        capital_gains["stcg_other"] = ask_amount("Short-Term Capital Gains (Other)")
        capital_gains["ltcg_other"] = ask_amount("Long-Term Capital Gains (Other)")
    else:
        capital_gains["stcg_other"] = 0
        capital_gains["ltcg_other"] = 0
    
    data["capital_gains"] = capital_gains
    
    # ========== SECTION 9: INCOME FROM OTHER SOURCES ==========
    print("\n╔════════════════════════════════════════════════════════════╗")
    print("║  SECTION 9: INCOME FROM OTHER SOURCES                      ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    other_sources = {}
    
    other_sources["savings_interest"] = ask_amount("Savings Account Interest")
    
    if ask_yes_no("Do you have fixed deposits?"):
        other_sources["fd_interest"] = ask_amount("FD Interest Income")
    else:
        other_sources["fd_interest"] = 0
    
    if ask_yes_no("Did you receive dividends?"):
        other_sources["dividends"] = ask_amount("Dividend Income")
    else:
        other_sources["dividends"] = 0
    
    if ask_yes_no("Any other income (gifts/lottery/winnings)?"):
        other_sources["other_income"] = ask_amount("Other Income")
    else:
        other_sources["other_income"] = 0
    
    data["other_sources"] = other_sources
    
    print("\n" + "="*60)
    print("✅ Data collection complete! Processing tax calculation...")
    print("="*60)
    
    return data


def display_results(result):
    """Display tax calculation results"""
    print("\n" + "="*60)
    print("=== TAX CALCULATION RESULTS ===")
    print("="*60)
    
    # DEBUG: Show ALL keys in result
    print("\n🔍 ALL KEYS IN RESULT:")
    for key, value in result.items():
        if not key.startswith('_'):
            print(f"   {key}: {value}")
    
    # Helper to safely convert to float
    def to_float(val):
        if val is None:
            return 0.0
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0
    
    print(f"\n📊 INCOME SUMMARY:")
    print(f"   Gross Salary: ₹{to_float(result.get('gross_salary', 0)):,.2f}")
    print(f"   House Property Income: ₹{to_float(result.get('income_from_house_property', 0)):,.2f}")
    print(f"   Capital Gains: ₹{to_float(result.get('total_capital_gains', 0)):,.2f}")
    print(f"   Other Sources: ₹{to_float(result.get('income_from_other_sources', 0)):,.2f}")
    print(f"   ─────────────────────────")
    print(f"   Gross Total Income (GTI): ₹{to_float(result.get('gross_total_income', 0)):,.2f}")
    
    print(f"\n💰 DEDUCTIONS APPLIED:")
    print(f"   Standard Deduction: ₹{to_float(result.get('standard_deduction_amount', 0)):,.2f}")
    print(f"   80C Deduction: ₹{to_float(result.get('deduction_80c', 0)):,.2f}")
    print(f"   80CCD(1B) NPS: ₹{to_float(result.get('deduction_80ccd1b', 0)):,.2f}")
    print(f"   80D Medical Insurance: ₹{to_float(result.get('deduction_80d', 0)):,.2f}")
    print(f"   80E Education Loan: ₹{to_float(result.get('deduction_80e', 0)):,.2f}")
    print(f"   80G Donations: ₹{to_float(result.get('deduction_80g', 0)):,.2f}")
    print(f"   80TTA/TTB Interest: ₹{to_float(result.get('deduction_80tta', 0)) + to_float(result.get('deduction_80ttb', 0)):,.2f}")
    
    print(f"\n📈 TOTALS:")
    print(f"   Total Chapter VI-A: ₹{to_float(result.get('total_chapter_via', 0)):,.2f}")
    print(f"   Total Deductions: ₹{to_float(result.get('total_deductions', 0)):,.2f}")
    print(f"   ─────────────────────────")
    print(f"   Taxable Income: ₹{to_float(result.get('taxable_income', 0)):,.2f}")
    
    print(f"\n🏷️  RULES FIRED:")
    tags = result.get('_tags', [])
    print(f"   {len(tags)} rules applied")
    if tags:
        for tag in tags[:10]:  # Show first 10
            print(f"   - {tag}")
    
    # Show trace of which rules computed which values
    print(f"\n📝 COMPUTATION TRACE:")
    trace = result.get('_trace', [])
    if trace:
        for entry in trace[:15]:  # Show first 15
            print(f"   {entry}")
    
    print("\n" + "="*60)


def save_test_case(data, result, filename="last_test.json"):
    """Save test case for future reference"""
    test_case = {
        "input": data,
        "output": {
            "gross_salary": result.get('gross_salary', 0),
            "deductions": {
                "standard": result.get('standard_deduction_amount', 0),
                "80c": result.get('deduction_80c', 0),
                "80ccd1b": result.get('deduction_80ccd1b', 0),
                "80d": result.get('deduction_80d', 0),
                "total": result.get('total_deductions', 0),
            },
            "rules_fired": result.get('_tags', [])
        }
    }
    
    with open(f"examples/{filename}", 'w') as f:
        json.dump(test_case, f, indent=2, default=str)
    
    print(f"\n💾 Test case saved to: examples/{filename}")


def main():
    """Main test runner"""
    while True:
        print("\n" + "="*60)
        print("Choose test mode:")
        print("1. Interactive input")
        print("2. Use sample_income_input.json")
        print("3. Load custom JSON file")
        print("4. Exit")
        print("="*60)
        
        choice = input("\nChoice (1-4): ").strip()
        
        if choice == "1":
            data = get_user_input()
        elif choice == "2":
            with open('examples/sample_income_input.json') as f:
                data = json.load(f)
            print("\n✓ Loaded sample_income_input.json")
        elif choice == "3":
            filepath = input("Enter JSON file path: ").strip()
            with open(filepath) as f:
                data = json.load(f)
            print(f"\n✓ Loaded {filepath}")
        elif choice == "4":
            print("\nGoodbye!")
            break
        else:
            print("\n❌ Invalid choice")
            continue
        
        # Run rule engine
        print("\n⚙️  Running tax rule engine...")
        regime = input("Regime (old/new) [old]: ").strip() or "old"
        
        # DEBUG: Show flattened data
        print("\n🔍 DEBUG - Flattened data being sent to engine:")
        from backend.tax_engine.rules.engine import flatten_input
        flattened = flatten_input(data)
        print(json.dumps(flattened, indent=2, default=str))
        input("\nPress Enter to continue...")
        
        try:
            result = run_rules(data, regime=regime, explain=False)
            
            # DEBUG: Show raw result
            print("\n🔍 DEBUG - Raw result from engine:")
            print(json.dumps(result, indent=2, default=str))
            input("\nPress Enter to see formatted results...")
            
            display_results(result)
            
            # Save option
            save = input("\nSave this test case? (y/n): ").lower() == 'y'
            if save:
                filename = input("Filename [last_test.json]: ").strip() or "last_test.json"
                save_test_case(data, result, filename)
        
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        # Continue or exit
        if input("\nRun another test? (y/n): ").lower() != 'y':
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
