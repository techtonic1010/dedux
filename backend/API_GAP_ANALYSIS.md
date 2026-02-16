# Backend API Audit - Gap Analysis

## Frontend Requirements vs Backend Implementation

### ✅ **Income Endpoints**
| Endpoint | Frontend Expects | Backend Has | Status |
|----------|------------------|-------------|--------|
| POST /api/income/submit | ✓ | ✓ `/submit` | ✅ EXISTS |
| GET /api/income/{session_id} | ✓ | ✓ `/summary/{user_id}` | ⚠️ PATH MISMATCH |
| POST /api/income/calculate-gti | ✓ | ❌ | ❌ MISSING |

**Issues:**
1. Frontend uses `session_id`, backend uses `user_id` 
2. Missing `/calculate-gti` endpoint

---

### ✅ **Deductions Endpoints**
| Endpoint | Frontend Expects | Backend Has | Status |
|----------|------------------|-------------|--------|
| POST /api/deductions/submit | ✓ | ✓ `/submit` | ✅ EXISTS |
| GET /api/deductions/{session_id} | ✓ | ✓ `/{user_id}` | ⚠️ PATH MISMATCH |
| POST /api/deductions/validate | ✓ | ❌ | ❌ MISSING |

**Issues:**
1. Frontend uses `session_id`, backend uses `user_id`
2. Missing `/validate` endpoint

---

### ❌ **Questions Endpoints** 
| Endpoint | Frontend Expects | Backend Has | Status |
|----------|------------------|-------------|--------|
| GET /api/questions/base | ✓ | ❌ (in /strategies/base-questions) | ❌ WRONG PREFIX |
| POST /api/questions/base/submit | ✓ | ✓ `/strategies/base-questions` | ❌ WRONG PREFIX |
| POST /api/questions/adaptive | ✓ | ✓ `/strategies/adaptive-questions` | ❌ WRONG PREFIX |
| POST /api/questions/adaptive/submit | ✓ | ❌ | ❌ MISSING |

**Issues:**
1. Frontend expects `/api/questions/*`, backend has `/api/strategies/*`
2. Missing adaptive questions submit endpoint

---

### ⚠️ **Tax Endpoints**
| Endpoint | Frontend Expects | Backend Has | Status |
|----------|------------------|-------------|--------|
| POST /api/tax/calculate/old | ✓ | ❌ | ❌ MISSING |
| POST /api/tax/calculate/new | ✓ | ❌ | ❌ MISSING |
| POST /api/tax/compare | ✓ | ✓ `/calculate` | ⚠️ PARTIAL |

**Issues:**
1. Backend has combined `/calculate` (returns both regimes)
2. Frontend expects separate old/new endpoints
3. Missing `/compare` as alias

---

### ⚠️ **Strategies Endpoints**
| Endpoint | Frontend Expects | Backend Has | Status |
|----------|------------------|-------------|--------|
| POST /api/strategies/predict | ✓ | ✓ `/filter` + `/score` | ⚠️ NAME MISMATCH |

**Issues:**
1. Frontend expects `/predict`, backend has `/filter` and `/score`

---

### ✅ **Recommendations Endpoints**
| Endpoint | Frontend Expects | Backend Has | Status |
|----------|------------------|-------------|--------|
| POST /api/recommendations/generate | ✓ | ✓ `/generate` | ✅ EXISTS |
| GET /api/recommendations/{strategy_id} | ✓ | ✓ `/{user_id}` | ⚠️ SEMANTICS |

**Issues:**
1. Frontend expects `strategy_id`, backend returns all user recommendations

---

## 📊 Summary

| Category | Total Expected | Exists | Missing | Mismatched |
|----------|---------------|--------|---------|------------|
| Income | 3 | 2 | 1 | 1 |
| Deductions | 3 | 2 | 1 | 1 |
| Questions | 4 | 2 | 2 | 2 |
| Tax | 3 | 1 | 2 | 0 |
| Strategies | 1 | 2 | 0 | 1 |
| Recommendations | 2 | 2 | 0 | 1 |
| **TOTAL** | **16** | **11** | **6** | **6** |

---

## 🔧 Action Plan

### Priority 1: Fix Path Mismatches (Quick)
1. Add router alias for `/api/questions` → redirect to `/api/strategies`
2. Change `user_id` to accept `session_id` as alias
3. Add `/api/tax/compare` as alias to `/calculate`

### Priority 2: Implement Missing Endpoints (Medium)
1. `POST /api/income/calculate-gti`
2. `POST /api/deductions/validate`
3. `GET /api/questions/base`
4. `POST /api/questions/adaptive/submit`
5. `POST /api/tax/calculate/old`
6. `POST /api/tax/calculate/new`

### Priority 3: Add New Router (Low)
1. Create `/api/questions` router that wraps `/api/strategies`
2. Maintain backward compatibility

---

## 🎯 Recommendation

**Approach 1: Fix Frontend API Calls (Fastest)**
- Update frontend `api.js` to match backend routes
- Changes: 6 path updates in frontend
- Time: 10 minutes

**Approach 2: Add Missing Backend Endpoints (Comprehensive)**
- Implement 6 missing endpoints
- Add path aliases for compatibility
- Time: 1-2 hours

**Approach 3: Hybrid (Recommended)**
- Fix critical mismatches (session_id vs user_id)
- Add missing calculation endpoints
- Update frontend for strategy/questions mismatch
- Time: 30 minutes

---

**Which approach would you like?**
