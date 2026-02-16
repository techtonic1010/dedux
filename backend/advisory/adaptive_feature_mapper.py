"""
Adaptive Feature Mapper - Maps adaptive question answers to ML model features

This module converts user answers from adaptive questions into the exact
feature format expected by the trained XGBoost models for each strategy.
"""

from typing import Dict, Any, List


class AdaptiveFeatureMapper:
    """
    Maps adaptive question answers to model features for all 17 strategies.
    
    Each strategy model expects specific features. This class ensures
    answers are converted to the exact feature names and formats used
    during model training.
    """
    
    def __init__(self):
        # Map strategy_id to its required features and conversion logic
        self.strategy_feature_map = {
            "ltcg_optimization": {
                "required_features": [
                    "has_equity_holdings",
                    "last_12m_realized_ltcg",
                    "unrealized_ltcg_estimate",
                    "holding_period_days_avg",
                    "willing_to_sell_and_rebuy",
                    "ltcg_near_threshold",
                    "total_potential_ltcg"
                ]
            },
            "donation_80g": {
                "required_features": [
                    "has_donations",
                    "donation_total",
                    "donation_mode_has_cash",
                    "donation_has_100pct_beneficiary",
                    "gross_total_income",
                    "has_receipts"
                ]
            },
            "gift_children": {
                "required_features": [
                    "children_adult",
                    "willing_to_gift_or_loan",
                    "amount_to_transfer",
                    "children_tax_bracket_low",
                    "transfer_cash_risk"
                ]
            },
            "huf_creation": {
                "required_features": [
                    "is_hindu",
                    "has_ancestral_property_or_business_income",
                    "willing_to_manage_huf",
                    "expected_income_for_huf",
                    "huf_viability_threshold_met"
                ]
            },
            "interest_parents_24b": {
                "required_features": [
                    "loan_from_parents",
                    "interest_paid_to_parents",
                    "parents_income_bracket",
                    "loan_documentation_exists",
                    "home_purchase_linked_to_loan",
                    "interest_payment_bank_trail"
                ]
            },
            "parent_investment_routing": {
                "required_features": [
                    "parents_age",
                    "parents_tax_bracket",
                    "willing_to_gift_funds_to_parents",
                    "expected_amount_to_gift",
                    "parents_investment_capacity_or_preference",
                    "parents_are_senior",
                    "gift_below_cash_penalty_threshold"
                ]
            },
            "joint_ownership": {
                "required_features": [
                    "is_joint_owner_with_spouse",
                    "is_co_borrower_on_loan",
                    "share_percentage_owned",
                    "spouses_different_tax_slabs",
                    "planned_sale_or_disposal"
                ]
            },
            "leave_encashment": {
                "required_features": [
                    "employment_type",
                    "expected_leave_encashment_amount",
                    "planned_retirement_or_resignation_date",
                    "has_unused_leave_balance",
                    "private_exemption_limit",
                    "eligible_under_private_limit"
                ]
            },
            "lta_exemption": {
                "required_features": [
                    "is_salaried_employee",
                    "company_provides_lta",
                    "travel_taken_this_block",
                    "travel_bills_available",
                    "lta_block_remaining",
                    "lta_claim_possible"
                ]
            },
            "loan_relatives": {
                "required_features": [
                    "loan_taken_from_relative",
                    "loan_used_for_house_or_business",
                    "interest_paid_to_relative",
                    "loan_agreement_exists",
                    "payments_through_bank",
                    "relative_tax_bracket_low"
                ]
            },
            "nps_80ccd1b_extra": {
                "required_features": [
                    "has_nps_account",
                    "willing_to_contribute_extra_nps",
                    "employer_nps_contribution_percent",
                    "total_80c_utilized_so_far",
                    "remaining_80c_capacity"
                ]
            },
            "senior_parent_insurance": {
                "required_features": [
                    "parents_age",
                    "parents_have_health_insurance",
                    "parents_medical_expenses_paid",
                    "diagnosed_specified_disease",
                    "medical_certificate_available",
                    "parents_are_senior"
                ]
            },
            "political_donation_80ggc": {
                "required_features": [
                    "donated_political_party",
                    "political_donation_amount",
                    "political_donation_non_cash",
                    "political_donation_pct_of_gti",
                    "donation_receipt_available"
                ]
            },
            "reinvest_ppf_80c": {
                "required_features": [
                    "has_ppf_account",
                    "ppf_account_open_year",
                    "ppf_withdrawable_amount",
                    "total_80c_utilized_so_far",
                    "willing_to_reinvest_ppf_or_topup",
                    "ppf_account_age_years",
                    "remaining_80c_capacity"
                ]
            },
            "rent_to_parents": {
                "required_features": [
                    "living_in_parents_house",
                    "paying_rent_to_parents",
                    "rent_amount_paid",
                    "parents_report_rental_income",
                    "landlord_pan_available",
                    "annual_rent_paid"
                ]
            },
            "salary_flexi": {
                "required_features": [
                    "is_salaried_employee",
                    "company_allows_flexi_benefits",
                    "uses_food_coupons",
                    "uses_reimbursements",
                    "taxable_salary_reduction_potential"
                ]
            },
            "setoff_capital_losses": {
                "required_features": [
                    "has_capital_losses",
                    "loss_amount_short_term",
                    "loss_amount_long_term",
                    "total_capital_loss",
                    "past_losses_carried_forward_years",
                    "planned_disposals_next_year"
                ]
            }
        }
    
    def map_answers_to_features(self, 
                                strategy_id: str, 
                                answers: Dict[str, Any],
                                base_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert adaptive question answers to model features for a specific strategy.
        
        Args:
            strategy_id: Strategy identifier
            answers: Dict of {question_id: answer_value}
            base_features: Features from base questions
            
        Returns:
            Complete feature dict with proper feature names
        """
        if strategy_id not in self.strategy_feature_map:
            return {}
        
        features = base_features.copy()
        required_features = self.strategy_feature_map[strategy_id]["required_features"]
        
        # Map each answer to its corresponding feature
        # Question IDs already match feature names in your mapping document
        for question_id, answer in answers.items():
            # Convert answer to appropriate type
            feature_value = self._convert_answer(answer)
            features[question_id] = feature_value
        
        # Ensure all required features exist (default to 0 if missing)
        for feature_name in required_features:
            if feature_name not in features:
                features[feature_name] = 0
                
        return features
    
    def _convert_answer(self, answer: Any) -> Any:
        """Convert answer to appropriate feature type."""
        if isinstance(answer, bool):
            return 1 if answer else 0
        elif isinstance(answer, (int, float)):
            return answer
        elif isinstance(answer, str):
            # Handle categorical/text answers
            if answer.lower() in ['yes', 'y', 'true']:
                return 1
            elif answer.lower() in ['no', 'n', 'false']:
                return 0
            # For option strings, try to extract numeric value
            return answer
        return 0
    
    def get_required_features(self, strategy_id: str) -> List[str]:
        """Get list of required features for a strategy."""
        if strategy_id in self.strategy_feature_map:
            return self.strategy_feature_map[strategy_id]["required_features"]
        return []
