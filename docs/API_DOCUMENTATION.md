# DEDUX API Documentation

## 🚀 Quick Start

### Start the API Server
```bash
# From project root
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**API will be available at:**
- Main API: `http://localhost:8000`
- Interactive Docs: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

---

## 📋 API Endpoints Overview

### **1. Income Disclosure APIs**

#### `POST /api/income/submit`
Submit all income sources in one request.

**Request Body:**
```json
{
  "user_id": "user_123",
  "financial_year": "2024-25",
  "salary": {
    "basic_salary": 600000,
    "hra_received": 180000,
    "special_allowance": 120000,
    "bonus": 50000,
    "employer_epf": 30000
  },
  "house_property": {
    "rental_income": 240000,
    "municipal_tax_paid": 12000,
    "home_loan_interest": 200000
  },
  "capital_gains": {
    "equity_stcg": 50000,
    "equity_ltcg": 150000
  },
  "other_sources": {
    "savings_interest": 45000,
    "fd_interest": 60000,
    "dividend_income": 20000
  }
}
```

**Response:**
```json
{
  "status": "success",
  "message": "All income sources submitted successfully",
  "data": {
    "user_id": "user_123",
    "financial_year": "2024-25",
    "income_breakdown": {
      "salary": 980000,
      "house_property": 28000,
      "capital_gains": 200000,
      "other_sources": 125000
    },
    "gross_total_income": 1333000,
    "validation_warnings": null
  },
  "next_steps": [
    "Review extracted/entered income values",
    "Proceed to deductions input",
    "Calculate tax under both regimes"
  ]
}
```

#### `GET /api/income/summary/{user_id}`
Retrieve saved income summary for a user.

---

### **2. Deductions APIs (Rule Engine - 43 Deductions)**

#### `POST /api/deductions/submit`
Submit all 43 deduction questions from rule engine.

**Request Body:**
```json
{
  "user_id": "user_123",
  "financial_year": "2024-25",
  "age": 35,
  "gross_salary": 980000,
  
  // Section 80C (10 components)
  "epf_employee": 50000,
  "ppf": 30000,
  "lic_premium": 25000,
  "elss": 20000,
  "home_loan_principal": 50000,
  
  // Section 80CCD(1B) - NPS Extra
  "nps_extra_80ccd1b": 50000,
  
  // Section 80D - Health Insurance
  "health_insurance_self": 15000,
  "health_insurance_parents": 20000,
  "parents_senior_citizen": false,
  
  // Section 80TTA - Savings Interest
  "savings_account_interest": 45000,
  
  // Section 80EEB - EV Loan
  "ev_loan_interest": 150000,
  
  // House Property
  "rental_income": 240000,
  "municipal_tax_paid": 12000,
  "home_loan_interest": 200000,
  "is_self_occupied": false,
  
  // Capital Gains
  "equity_ltcg": 150000,
  "equity_stcg": 50000,
  
  // Other Income
  "fd_interest": 60000,
  "dividend_income": 20000
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Deductions processed successfully",
  "data": {
    "user_id": "user_123",
    "financial_year": "2024-25",
    "total_deductions": 360000,
    "deduction_breakdown": {
      "section_80c": 150000,
      "section_80ccd1b": 50000,
      "section_80d": 35000,
      "section_80tta": 10000,
      "section_80eeb": 150000,
      "house_property_loss": -146000
    },
    "taxable_income_old_regime": 827000,
    "taxable_income_new_regime": 1333000,
    "warnings": [
      "Section 80C limit of ₹1.5L reached. Additional investments won't provide extra deduction."
    ],
    "recommendations": [
      "Consider NPS Tier-1 contribution for additional ₹50K deduction under 80CCD(1B)"
    ]
  }
}
```

#### `GET /api/deductions/{user_id}`
Retrieve saved deductions.

#### `GET /api/deductions/metadata/all`
Get metadata about all 43 deductions (limits, eligibility, etc.).

---

### **3. ML Strategy APIs (CA Advisory System)**

#### `POST /api/strategies/base-questions`
**STEP 1:** Submit 14 base questions for initial setup.

**Request Body:**
```json
{
  "user_id": "user_123",
  "financial_year": "2024-25",
  "age": 35,
  "gross_total_income": 1333000,
  "tax_paid_last_year": 200000,
  "total_investments": 175000,
  "equity_investments": 70000,
  "debt_investments": 105000,
  "owns_house": true,
  "has_rental_property": true,
  "salaried": true,
  "business_income": 0,
  "has_dependents": true,
  "medical_expenses": 35000,
  "donated_to_charity": false
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Base questions submitted successfully",
  "data": {
    "user_id": "user_123",
    "financial_year": "2024-25",
    "questions_answered": 14,
    "ready_for_scoring": true
  },
  "next_step": "POST /api/strategies/filter to score all 17 strategies"
}
```

#### `POST /api/strategies/filter`
**STEP 2:** Run all 17 XGBoost models and filter top strategies.

**Request Body:** Same as base-questions

**Response:**
```json
{
  "status": "success",
  "message": "Scored all 17 strategies, filtered top 3",
  "data": {
    "user_id": "user_123",
    "all_strategies": [
      {
        "strategy_id": "leave_encashment",
        "strategy_name": "Leave Encashment",
        "score": 0.486,
        "rank": 1,
        "category": "optimization",
        "estimated_savings_min": 20000,
        "estimated_savings_max": 150000
      },
      {
        "strategy_id": "political_donation_80ggc",
        "strategy_name": "Political Donation 80GGC",
        "score": 0.186,
        "rank": 2,
        "category": "deduction",
        "estimated_savings_min": 10000,
        "estimated_savings_max": 50000
      },
      // ... 15 more strategies
    ],
    "top_strategies": [
      // Top 3 strategies with score >= 0.10
    ],
    "filtered_count": 3,
    "threshold_used": 0.10
  },
  "next_step": "POST /api/strategies/adaptive-questions to get detailed questions for selected strategies"
}
```

#### `POST /api/strategies/adaptive-questions`
**STEP 3:** Get 5-6 adaptive questions for each selected strategy.

**Request Body:**
```json
{
  "user_id": "user_123",
  "strategy_ids": ["leave_encashment", "political_donation_80ggc", "setoff_capital_losses"]
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Retrieved 16 adaptive questions for 3 strategies",
  "data": {
    "user_id": "user_123",
    "strategy_questions": {
      "leave_encashment": [
        {
          "question_id": "le_org_type",
          "question_text": "What type of organization do you work for?",
          "question_type": "choice",
          "options": ["Government", "PSU", "Private Company", "Startup"],
          "validation": {"required": true}
        },
        // ... 4 more questions
      ],
      "political_donation_80ggc": [
        // ... 5 questions
      ],
      "setoff_capital_losses": [
        // ... 6 questions
      ]
    },
    "total_questions": 16
  },
  "next_step": "POST /api/strategies/score to submit answers and get final scores"
}
```

#### `POST /api/strategies/score`
**STEP 4:** Submit adaptive answers and get final refined scores.

**Request Body:**
```json
{
  "user_id": "user_123",
  "strategy_answers": {
    "leave_encashment": {
      "le_org_type": "PSU",
      "le_payout_amount": "2-5 lakhs",
      "le_timing": "Within 6 months",
      "le_leave_days": ">30 days",
      "le_flexibility": "Yes"
    },
    "political_donation_80ggc": {
      "pd_donated_before": "No",
      "pd_donation_amount": "10000-50000",
      "pd_documented": "Yes",
      "pd_registered_party": "Yes",
      "pd_willing": "Yes"
    }
  }
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Refined 3 strategies, 3 will get recommendations",
  "data": {
    "user_id": "user_123",
    "final_scores": [
      {
        "strategy_id": "leave_encashment",
        "strategy_name": "Leave Encashment Optimization",
        "initial_score": 0.486,
        "refined_score": 0.612,
        "applicability": "HIGH",
        "confidence": 0.85,
        "will_receive_recommendation": true
      },
      {
        "strategy_id": "political_donation_80ggc",
        "strategy_name": "Political Donation",
        "initial_score": 0.186,
        "refined_score": 0.231,
        "applicability": "MEDIUM",
        "confidence": 0.71,
        "will_receive_recommendation": true
      },
      {
        "strategy_id": "setoff_capital_losses",
        "strategy_name": "Capital Loss Set-off",
        "initial_score": 0.149,
        "refined_score": 0.168,
        "applicability": "LOW",
        "confidence": 0.65,
        "will_receive_recommendation": true
      }
    ]
  },
  "next_step": "POST /api/recommendations/generate to get implementation plans"
}
```

#### `GET /api/strategies/metadata/all`
Get metadata about all 17 strategies.

---

### **4. Recommendations APIs**

#### `POST /api/recommendations/generate`
**STEP 5:** Generate comprehensive CA-quality recommendations.

**Request Body:**
```json
{
  "user_id": "user_123",
  "strategy_ids": ["leave_encashment", "political_donation_80ggc", "setoff_capital_losses"],
  "user_context": {
    // All base + adaptive answers
    "age": 35,
    "gross_total_income": 1333000,
    // ... more fields
  }
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Generated 3 comprehensive recommendations",
  "data": {
    "user_id": "user_123",
    "recommendations": [
      {
        "strategy_id": "leave_encashment",
        "strategy_name": "Leave Encashment Optimization",
        "short_description": "Optimize leave encashment to reduce tax burden",
        "detailed_explanation": "Leave encashment at retirement is tax-exempt up to ₹3 lakhs for non-government employees...",
        
        "estimated_savings_min": 20000,
        "estimated_savings_typical": 75000,
        "estimated_savings_max": 150000,
        
        "implementation_steps": [
          {
            "step_number": 1,
            "action": "Check your current leave balance with HR",
            "timeline": "Immediate",
            "priority": "HIGH"
          },
          {
            "step_number": 2,
            "action": "Calculate potential encashment amount",
            "timeline": "Within 7 days",
            "priority": "HIGH"
          },
          // ... 8 more steps
        ],
        
        "requirements": [
          "Employment in PSU or private company",
          "Accumulated leave balance",
          "Proper documentation from HR",
          "Retirement or resignation notice"
        ],
        
        "risks_and_warnings": [
          "⚠️ Encashment amount exceeding ₹3L is fully taxable",
          "⚠️ Only available at time of retirement/resignation",
          "⚠️ Company policy may restrict encashment days"
        ],
        
        "documentation_needed": [
          "Leave balance certificate from HR",
          "Salary structure with daily rate",
          "Form 16 from employer",
          "Resignation/retirement letter"
        ],
        
        "timeline": "2-4 weeks",
        "complexity": "MEDIUM",
        "legal_validity": "Fully compliant under Income Tax Act Section 10(10AA)",
        "confidence_score": 0.85
      },
      // ... 2 more complete recommendations
    ],
    "summary": {
      "total_strategies": 3,
      "total_implementation_steps": 24,
      "estimated_total_savings_range": "₹45,000 - ₹2,50,000",
      "complexity_breakdown": {
        "easy": 0,
        "medium": 2,
        "complex": 1
      },
      "average_timeline": "2-4 weeks"
    }
  }
}
```

#### `GET /api/recommendations/{user_id}`
Retrieve saved recommendations.

#### `GET /api/recommendations/{user_id}/export`
Export recommendations as PDF (coming soon).

#### `POST /api/recommendations/{user_id}/feedback`
Submit feedback on implemented strategies.

---

### **5. Tax Calculation APIs**

#### `POST /api/tax/calculate`
Calculate tax under old vs new regime (final step).

**Request Body:**
```json
{
  "user_id": "user_123",
  "financial_year": "2024-25",
  "gross_total_income": 1333000,
  "salary_income": 980000,
  "house_property_income": -146000,
  "capital_gains_ltcg": 150000,
  "other_income": 125000,
  "total_deductions": 360000,
  "section_80c": 150000,
  "section_80d": 35000,
  "section_80ccd1b": 50000,
  "age": 35,
  "regime_preference": null
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Tax calculated for both regimes",
  "data": {
    "user_id": "user_123",
    "financial_year": "2024-25",
    
    "old_regime": {
      "regime_name": "OLD REGIME",
      "gross_total_income": 1333000,
      "total_deductions": 360000,
      "taxable_income": 827000,
      "tax_before_rebate": 87700,
      "rebate_87a": 0,
      "surcharge": 0,
      "health_cess": 3508,
      "total_tax": 91208,
      "effective_tax_rate": 6.84,
      "tax_slabs": [
        {"income_from": 0, "income_to": 250000, "rate": 0, "tax_on_slab": 0},
        {"income_from": 250000, "income_to": 500000, "rate": 5, "tax_on_slab": 12500},
        {"income_from": 500000, "income_to": 1000000, "rate": 20, "tax_on_slab": 65400}
      ]
    },
    
    "new_regime": {
      "regime_name": "NEW REGIME",
      "gross_total_income": 1333000,
      "total_deductions": 0,
      "taxable_income": 1333000,
      "tax_before_rebate": 123300,
      "rebate_87a": 0,
      "surcharge": 0,
      "health_cess": 4932,
      "total_tax": 128232,
      "effective_tax_rate": 9.62,
      "tax_slabs": [
        {"income_from": 0, "income_to": 300000, "rate": 0, "tax_on_slab": 0},
        {"income_from": 300000, "income_to": 700000, "rate": 5, "tax_on_slab": 20000},
        {"income_from": 700000, "income_to": 1000000, "rate": 10, "tax_on_slab": 30000},
        {"income_from": 1000000, "income_to": 1200000, "rate": 15, "tax_on_slab": 30000},
        {"income_from": 1200000, "income_to": 1500000, "rate": 20, "tax_on_slab": 26600}
      ]
    },
    
    "recommended_regime": "old_regime",
    "savings_by_choosing_recommended": 37024
  }
}
```

#### `GET /api/tax/{user_id}`
Retrieve saved tax calculation.

#### `GET /api/tax/regimes/compare`
Get metadata comparing old vs new regime.

#### `POST /api/tax/{user_id}/download`
Download tax computation as PDF (coming soon).

---

### **6. Utility Endpoints**

#### `GET /`
Root endpoint with welcome message.

#### `GET /api/health`
Health check - verifies all components operational.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": 1738968234.123,
  "components": {
    "ml_models": {
      "status": "ok",
      "models_loaded": 17,
      "expected": 17
    },
    "rule_engine": {
      "status": "ok",
      "message": "Tax calculation engine operational"
    },
    "advisory_system": {
      "status": "ok",
      "message": "CA advisory system operational"
    }
  }
}
```

#### `GET /api/version`
Get API version and capabilities.

---

## 🔄 Complete User Flow

### **Option 1: Tax Calculation Only (Rule Engine)**
1. `POST /api/income/submit` - Submit all income
2. `POST /api/deductions/submit` - Submit 43 deduction questions
3. `POST /api/tax/calculate` - Calculate tax (old vs new regime)

### **Option 2: CA Advisory Only (ML Recommendations)**
1. `POST /api/strategies/base-questions` - Submit 14 base questions
2. `POST /api/strategies/filter` - Get ML scores for 17 strategies
3. `POST /api/strategies/adaptive-questions` - Get detailed questions
4. `POST /api/strategies/score` - Submit answers, get refined scores
5. `POST /api/recommendations/generate` - Get implementation plans

### **Option 3: Complete Flow (Both Systems)**
1. Submit income (`/api/income/submit`)
2. Run CA advisory (steps 1-5 from Option 2)
3. Submit deductions (`/api/deductions/submit`)
4. Calculate tax (`/api/tax/calculate`)
5. Get final report with recommendations + tax comparison

---

## 🛠️ Error Handling

All endpoints return consistent error format:

```json
{
  "status": "error",
  "message": "Human-readable error message",
  "errors": [
    {
      "field": "gross_salary",
      "message": "Must be positive number"
    }
  ],
  "code": "VALIDATION_ERROR"
}
```

**HTTP Status Codes:**
- `200` - Success
- `201` - Created (after POST)
- `400` - Bad Request (validation error)
- `404` - Not Found
- `422` - Unprocessable Entity
- `500` - Internal Server Error

---

## 🔐 Security Notes

1. **Authentication**: Add JWT authentication before production
2. **Rate Limiting**: Implement rate limits per user/IP
3. **Input Validation**: All inputs validated with Pydantic
4. **CORS**: Update `allow_origins` with frontend URL
5. **HTTPS**: Use HTTPS in production
6. **API Keys**: Add API key authentication for external clients

---

## 📊 Performance Tips

1. **Caching**: Cache strategy scores for 24 hours
2. **Batch Processing**: Process multiple users in parallel
3. **Model Loading**: ML models loaded once at startup
4. **Database**: Add PostgreSQL/MongoDB for persistence
5. **CDN**: Serve static resources via CDN

---

## 🧪 Testing the API

### Using cURL:
```bash
# Health check
curl http://localhost:8000/api/health

# Submit income
curl -X POST http://localhost:8000/api/income/submit \
  -H "Content-Type: application/json" \
  -d @sample_income.json

# ML scoring
curl -X POST http://localhost:8000/api/strategies/filter \
  -H "Content-Type: application/json" \
  -d @base_questions.json
```

### Using Python:
```python
import requests

# Submit base questions
response = requests.post(
    "http://localhost:8000/api/strategies/filter",
    json={
        "user_id": "user_123",
        "age": 35,
        "gross_total_income": 1333000,
        # ... more fields
    }
)

print(response.json())
```

---

## 📝 Next Steps for Production

1. **Database Integration**
   - Add PostgreSQL for user data persistence
   - Store income, deductions, recommendations
   - User authentication and sessions

2. **Frontend Development**
   - React/Vue app consuming these APIs
   - Multi-step forms matching API flow
   - Real-time validation

3. **Deployment**
   - Docker containerization
   - Deploy on AWS/GCP/Azure
   - CI/CD pipeline with GitHub Actions

4. **Monitoring**
   - Add logging (ELK stack)
   - Error tracking (Sentry)
   - Performance monitoring (New Relic)

5. **Additional Features**
   - PDF report generation
   - Email notifications
   - Payment integration (for premium features)
   - Mobile app (React Native)
