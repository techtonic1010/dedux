# Strategy Identification & Adaptive Questions Flow

## Complete Flow Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER COMPLETES BASE QUESTIONS                │
│                         (16 Questions on Frontend)                   │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    FRONTEND: base-questions.js                       │
│  Lines 620-650: Submit to /api/strategies/filter                    │
│  Payload: { equity_holdings: true, married: true, ... }             │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│           BACKEND: POST /api/strategies/filter                       │
│           File: backend/api/strategies.py (Lines 147-234)            │
│                                                                       │
│  1. Load base_questions.json with enabled_strategies mapping         │
│  2. For each question answered YES → collect enabled strategies      │
│  3. Return unique set of enabled strategy IDs                        │
│                                                                       │
│  Response:                                                            │
│  {                                                                    │
│    "data": {                                                          │
│      "top_strategies": [                                              │
│        { "strategy_id": "ltcg_optimization", "name": "...", ... },   │
│        { "strategy_id": "huf_creation", "name": "...", ... },        │
│        ...                                                            │
│      ],                                                               │
│      "filtered_count": 13,                                            │
│      "mapping_method": "deterministic"                                │
│    }                                                                  │
│  }                                                                    │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│              FRONTEND: Store & Navigate                              │
│  localStorage.setItem('identified_strategies', JSON.stringify(...))  │
│  Router.navigate('adaptive-questions')                               │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│          FRONTEND: adaptive-questions.js LOADS                       │
│  1. loadIdentifiedStrategies() - reads from localStorage             │
│  2. generateQuestions() - calls backend API                          │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│     FRONTEND: POST /api/strategies/adaptive-questions                │
│     File: frontend/js/pages/adaptive-questions.js (Lines 38-90)     │
│                                                                       │
│  Payload:                                                             │
│  {                                                                    │
│    "user_id": "user_123",                                             │
│    "strategy_ids": [                                                  │
│      "ltcg_optimization",                                             │
│      "huf_creation",                                                  │
│      "joint_ownership",                                               │
│      ...                                                              │
│    ]                                                                  │
│  }                                                                    │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│      BACKEND: POST /api/strategies/adaptive-questions                │
│      File: backend/api/strategies.py (Lines 260-310)                 │
│                                                                       │
│  1. Load AdaptiveQuestioner from backend/advisory/                   │
│  2. Load strategy_specific_questions.json                            │
│  3. Filter questions for requested strategy IDs only                 │
│  4. Return 5-6 questions per strategy                                │
│                                                                       │
│  Response:                                                            │
│  {                                                                    │
│    "data": {                                                          │
│      "strategy_questions": {                                          │
│        "ltcg_optimization": [                                         │
│          {                                                            │
│            "question_id": "ltcg_amount",                              │
│            "question_text": "What is your LTCG amount?",              │
│            "question_type": "range",                                  │
│            "options": ["<50k", "50k-1L", "1L-2L", ">2L"]            │
│          },                                                           │
│          ...                                                          │
│        ],                                                             │
│        "huf_creation": [ ... ],                                       │
│        ...                                                            │
│      },                                                               │
│      "total_questions": 65                                            │
│    }                                                                  │
│  }                                                                    │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│           FRONTEND: Render Adaptive Questions                        │
│  1. Transform backend format to frontend format                      │
│  2. Display questions grouped by strategy                            │
│  3. User answers 5-6 questions per enabled strategy                  │
│  4. Submit answers to /api/strategies/score for ML scoring           │
└─────────────────────────────────────────────────────────────────────┘
```

## Key Changes with Deterministic Mapping

### BEFORE (ML-based):
- Base questions → ML score ALL 17 strategies → Filter top 7
- **Problem**: Base questions don't have features ML models need
- **Result**: Inaccurate scores, feature mismatch

### AFTER (Deterministic + ML):
- Base questions → **Deterministic mapping** → Enable N strategies (variable count)
- User answers adaptive questions for enabled strategies only
- **Then** ML scoring with complete feature set from adaptive answers
- **Result**: Accurate predictions, no feature mismatch

## Data Flow Summary

1. **Base Questions** (16 questions) → **Deterministic Mapping**
   - Returns: N enabled strategies (can be 1-17, typically 5-13)
   - No ML involved, pure rule-based

2. **Adaptive Questions** (5-6 per strategy)
   - Frontend fetches from backend: `/api/strategies/adaptive-questions`
   - Backend loads from: `backend/advisory/strategy_specific_questions.json`
   - Returns: Strategy-specific detailed questions

3. **ML Scoring** (after adaptive answers)
   - Submit to: `/api/strategies/score`
   - Uses: StrategyScorer with 17 XGBoost models
   - Returns: Top 4 strategies with confidence scores

## Files Modified

### Backend
- `backend/advisory/base_questions.json` - Added `enabled_strategies` arrays
- `backend/api/strategies.py` (Lines 147-234) - Deterministic mapping logic

### Frontend  
- `frontend/js/pages/adaptive-questions.js` (Lines 38-90) - API call to backend
- Changed from hardcoded questions to dynamic backend fetch

## Testing the Flow

```bash
# 1. Submit base questions
curl -X POST http://127.0.0.1:8000/api/strategies/filter \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "equity_holdings": true, "married": true, "salaried_employee": true}'

# Response: top_strategies array with enabled strategy IDs

# 2. Get adaptive questions for those strategies
curl -X POST http://127.0.0.1:8000/api/strategies/adaptive-questions \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "strategy_ids": ["ltcg_optimization", "huf_creation", "nps_80ccd1b_extra"]}'

# Response: strategy_questions object with questions for each strategy
```

## Benefits

1. ✅ **No Feature Mismatch**: Base questions only enable/disable strategies
2. ✅ **Variable Strategy Count**: Not limited to "top 7", can be any count
3. ✅ **Faster Initial Response**: No 3-5s ML loading upfront
4. ✅ **Relevant Questions Only**: User sees questions for applicable strategies
5. ✅ **ML with Full Features**: Models run after collecting detailed data
