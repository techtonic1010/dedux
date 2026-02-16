"""
FastAPI endpoints for ML-powered strategy recommendations
6-step CA advisory flow: Base Questions → Scoring → Adaptive Questions → Refinement
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from decimal import Decimal


router = APIRouter(prefix="/api/strategies", tags=["ML Strategy Advisory"])

# Global model cache - load models once on server startup
_model_cache = {
    "scorer": None,
    "ranker": None,
    "builder": None
}

def get_cached_scorer():
    """Lazy load and cache the StrategyScorer"""
    if _model_cache["scorer"] is None:
        from backend.advisory.strategy_scorer import StrategyScorer
        _model_cache["scorer"] = StrategyScorer()
        print("✅ StrategyScorer models loaded and cached")
    return _model_cache["scorer"]

def get_cached_ranker():
    """Lazy load and cache the StrategyRanker"""
    if _model_cache["ranker"] is None:
        from backend.advisory.strategy_ranker import StrategyRanker
        _model_cache["ranker"] = StrategyRanker()
    return _model_cache["ranker"]

def get_cached_builder():
    """Lazy load and cache the FeatureBuilder"""
    if _model_cache["builder"] is None:
        from backend.advisory.feature_builder import FeatureBuilder
        _model_cache["builder"] = FeatureBuilder()
    return _model_cache["builder"]


class BaseQuestionsInput(BaseModel):
    """16 base questions for deterministic strategy mapping"""
    user_id: str
    session_id: Optional[str] = None
    financial_year: str = Field(default="2025")
    
    # Question 1: Equity investments
    equity_holdings: Optional[bool] = False
    
    # Question 2: Donations
    donations: Optional[bool] = False
    
    # Question 3: Adult children
    adult_children: Optional[bool] = False
    
    # Question 4: Parents alive
    parents_exist: Optional[bool] = False
    
    # Question 5: Parents' income (conditional)
    parents_income: Optional[int] = 0  # 0=no income, 1=2.5-5L, 2=5-10L, 3=>10L
    
    # Question 6: Married
    married: Optional[bool] = False
    
    # Question 7: Spouse income (conditional)
    spouse_income: Optional[bool] = False
    
    # Question 8: House ownership
    home_ownership: Optional[bool] = False
    
    # Question 9: Home loan
    home_loan: Optional[bool] = False
    
    # Question 10: Senior citizen
    senior_citizen: Optional[bool] = False
    
    # Question 11: Health issues
    health_issues: Optional[bool] = False
    
    # Question 12: Business income
    business_income: Optional[bool] = False
    
    # Question 13: Rental income
    rental_income: Optional[bool] = False
    
    # Question 14: Education loan
    education_loan: Optional[bool] = False
    
    # Question 15: Salaried employee
    salaried_employee: Optional[bool] = False
    
    # Question 16: Extended family
    family_relationships: Optional[bool] = False


class StrategyScore(BaseModel):
    """Individual strategy score from ML models"""
    strategy_id: str
    strategy_name: str
    score: float  # 0-1 probability
    rank: int
    category: str
    estimated_savings_min: float
    estimated_savings_max: float


class ScoringResponse(BaseModel):
    """Response after ML scoring of all 17 strategies"""
    user_id: str
    all_strategies: List[StrategyScore]
    top_strategies: List[StrategyScore]
    filtered_count: int
    threshold_used: float


@router.post("/base-questions", status_code=status.HTTP_201_CREATED)
async def submit_base_questions(input_data: BaseQuestionsInput) -> Dict:
    """
    STEP 1: Submit 14 base questions
    Saves data and prepares for ML scoring
    
    Flow:
    - Frontend collects 14 basic questions
    - Backend validates and stores
    - Returns confirmation to proceed to scoring
    """
    try:
        # TODO: Save to database
        
        return {
            "status": "success",
            "message": "Base questions submitted successfully",
            "data": {
                "user_id": input_data.user_id,
                "financial_year": input_data.financial_year,
                "questions_answered": 14,
                "ready_for_scoring": True
            },
            "next_step": "POST /api/strategies/filter to score all 17 strategies"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing base questions: {str(e)}"
        )


@router.post("/filter")
async def filter_strategies(input_data: BaseQuestionsInput) -> Dict:
    """
    STEP 2: Deterministic Strategy Mapping
    Map base question answers to applicable strategies (no ML scoring)
    
    Flow:
    1. Load base_questions.json with strategy mappings
    2. For each question answered YES/non-empty, enable listed strategies
    3. Return unique set of enabled strategies
    4. User proceeds to adaptive questions for enabled strategies only
    
    Returns:
    - List of enabled strategies based on deterministic rules
    - No ML scoring at this stage (moved to after adaptive questions)
    """
    try:
        # Load base questions with strategy mappings
        import json
        from pathlib import Path
        
        base_questions_path = Path(__file__).parent.parent / "advisory" / "base_questions.json"
        with open(base_questions_path, 'r') as f:
            base_config = json.load(f)
            base_questions = base_config.get("questions", [])
        
        # Load strategy metadata
        registry_path = Path(__file__).parent.parent / "advisory" / "strategy_registry.json"
        with open(registry_path, 'r') as f:
            registry = json.load(f)
            strategy_metadata = {s["id"]: s for s in registry.get("strategies", [])}
        
        # Collect enabled strategies based on answers
        enabled_strategy_ids = set()
        answers = input_data.model_dump()
        
        for question in base_questions:
            question_id = question["id"]
            enabled_strategies = question.get("enabled_strategies", [])
            
            # Check if question was answered positively
            answer = answers.get(question_id)
            
            # For boolean questions: check if True
            if question["type"] == "boolean" and answer is True:
                enabled_strategy_ids.update(enabled_strategies)
            
            # For range questions: check if value > 0 (not "No income")
            elif question["type"] == "range" and answer is not None and answer > 0:
                enabled_strategy_ids.update(enabled_strategies)
            
            # For numeric questions: check if non-zero
            elif question["type"] in ["number", "text"] and answer:
                enabled_strategy_ids.update(enabled_strategies)
        
        # Build response with enabled strategies
        enabled_strategies = []
        for idx, strategy_id in enumerate(sorted(enabled_strategy_ids), start=1):
            meta = strategy_metadata.get(strategy_id, {})
            enabled_strategies.append({
                "strategy_id": strategy_id,
                "strategy_name": meta.get("name", strategy_id),
                "rank": idx,
                "category": meta.get("category", "unknown"),
                "description": meta.get("description", "")
            })
        
        return {
            "status": "success",
            "message": f"Identified {len(enabled_strategies)} applicable strategies based on your profile",
            "data": {
                "user_id": input_data.user_id,
                "all_strategies": enabled_strategies,  # For backward compatibility
                "top_strategies": enabled_strategies,  # Enabled strategies
                "filtered_count": len(enabled_strategies),
                "mapping_method": "deterministic"
            },
            "next_step": f"POST /api/strategies/adaptive-questions to get detailed questions for {len(enabled_strategies)} strategies"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error mapping strategies: {str(e)}"
        )


class AdaptiveQuestionsRequest(BaseModel):
    """Request to get adaptive questions for selected strategies"""
    user_id: str
    strategy_ids: List[str] = Field(min_length=1)  # Allow all deterministically matched strategies


class AdaptiveQuestion(BaseModel):
    """Single adaptive question"""
    question_id: str
    question_text: str
    question_type: str  # "yes_no", "number", "choice"
    options: Optional[List[str]] = None
    validation: Optional[Dict] = None


class AdaptiveQuestionsResponse(BaseModel):
    """Response with adaptive questions for selected strategies"""
    user_id: str
    strategy_questions: Dict[str, List[AdaptiveQuestion]]
    total_questions: int


@router.post("/adaptive-questions")
async def get_adaptive_questions(request: AdaptiveQuestionsRequest) -> Dict:
    """
    STEP 3: Get adaptive questions for top 7 strategies
    Each strategy has 5-6 detailed questions (total ~35-42 questions)
    
    Flow:
    - Frontend sends selected strategy IDs from Step 2 (top 7)
    - Backend loads questions from strategy_specific_questions.json
    - Returns questions grouped by strategy
    
    Returns:
    - 5-6 questions per strategy
    - Question types (yes/no, number, multiple choice)
    - Validation rules for each question
    """
    try:
        from backend.advisory.adaptive_questioner import AdaptiveQuestioner
        
        questioner = AdaptiveQuestioner()
        questions_dict = questioner.get_questions(request.strategy_ids)
        
        # Format response
        strategy_questions = {}
        total_questions = 0
        
        for strategy_id, questions in questions_dict.items():
            formatted_questions = []
            for q in questions:
                formatted_questions.append({
                    "question_id": q["id"],
                    "question_text": q["text"],
                    "question_type": q["type"],
                    "options": q.get("options"),
                    "validation": q.get("validation")
                })
                total_questions += 1
            
            strategy_questions[strategy_id] = formatted_questions
        
        return {
            "status": "success",
            "message": f"Retrieved {total_questions} adaptive questions for {len(request.strategy_ids)} strategies",
            "data": {
                "user_id": request.user_id,
                "strategy_questions": strategy_questions,
                "total_questions": total_questions
            },
            "next_step": "POST /api/strategies/score to submit answers and get final scores"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting adaptive questions: {str(e)}"
        )


class AdaptiveAnswers(BaseModel):
    """Answers to adaptive questions - scoring based on adaptive features only"""
    user_id: str
    strategy_answers: Dict[str, Dict[str, Any]]  # {strategy_id: {question_id: answer}}


class FinalStrategyScore(BaseModel):
    """Final refined strategy score with applicability"""
    strategy_id: str
    strategy_name: str
    initial_score: float
    refined_score: float
    applicability: str  # "HIGH", "MEDIUM", "LOW"
    confidence: float
    will_receive_recommendation: bool


@router.post("/score")
async def score_with_adaptive_answers(answers: AdaptiveAnswers) -> Dict:
    """
    STEP 4: Final ML scoring with adaptive features ONLY
    
    Flow:
    1. Receive adaptive question answers for each strategy
    2. Map adaptive answers to model features using AdaptiveFeatureMapper
    3. Score each strategy with its XGBoost model using adaptive features
    4. Rank by probability and return top strategies
    
    Returns:
    - ML probability scores for each strategy
    - Confidence levels (HIGH/MEDIUM/LOW)
    - Top strategies ranked by score
    """
    try:
        from backend.advisory.adaptive_feature_mapper import AdaptiveFeatureMapper
        import json
        from pathlib import Path
        
        # Get cached scorer
        scorer = get_cached_scorer()
        mapper = AdaptiveFeatureMapper()
        
        # Load strategy metadata
        registry_path = Path(__file__).parent.parent / "advisory" / "strategy_registry.json"
        with open(registry_path, 'r') as f:
            registry = json.load(f)
            strategy_metadata = {s["id"]: s for s in registry.get("strategies", [])}
        
        # Score each strategy with its specific features
        strategy_scores = {}
        
        for strategy_id, strategy_answers in answers.strategy_answers.items():
            # Map adaptive answers to model features (no base features)
            complete_features = mapper.map_answers_to_features(
                strategy_id, 
                strategy_answers, 
                {}  # Empty base_features - scoring on adaptive answers only
            )
            
            # Score this strategy with its model
            try:
                score = scorer.score_strategy(strategy_id, complete_features)
                strategy_scores[strategy_id] = {
                    "strategy_id": strategy_id,
                    "strategy_name": strategy_metadata.get(strategy_id, {}).get("name", strategy_id),
                    "probability": score,
                    "confidence": "HIGH" if score >= 0.6 else "MEDIUM" if score >= 0.4 else "LOW",
                    "category": strategy_metadata.get(strategy_id, {}).get("category", "unknown")
                }
            except Exception as e:
                print(f"⚠️ Error scoring {strategy_id}: {str(e)}")
                strategy_scores[strategy_id] = {
                    "strategy_id": strategy_id,
                    "strategy_name": strategy_metadata.get(strategy_id, {}).get("name", strategy_id),
                    "probability": 0.0,
                    "confidence": "LOW",
                    "category": strategy_metadata.get(strategy_id, {}).get("category", "unknown"),
                    "error": str(e)
                }
        
        # Sort by probability
        sorted_strategies = sorted(
            strategy_scores.values(), 
            key=lambda x: x["probability"], 
            reverse=True
        )
        
        # Add ranking
        for idx, strategy in enumerate(sorted_strategies, 1):
            strategy["rank"] = idx
        
        # Identify top 4 for recommendations
        top_4 = sorted_strategies[:4]
        
        return {
            "status": "success",
            "message": f"Scored {len(strategy_scores)} strategies using ML models",
            "data": {
                "user_id": answers.user_id,
                "all_scores": sorted_strategies,
                "top_4_strategies": top_4,
                "total_scored": len(strategy_scores)
            },
            "next_step": "POST /api/recommendations to get detailed implementation plans for top 4"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scoring strategies: {str(e)}"
        )
        for idx, strategy in enumerate(sorted_strategies, 1):
            strategy["rank"] = idx
        
        return {
            "status": "success",
            "message": f"Refined {len(final_scores)} strategies, top {top_4_count} will receive detailed implementation plans",
            "data": {
                "user_id": answers.user_id,
                "final_scores": final_scores,
                "top_4_for_recommendations": top_4_count
            },
            "next_step": f"POST /api/recommendations/generate to get implementation plans for top {top_4_count} strategies"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error refining strategies: {str(e)}"
        )


@router.get("/metadata/all")
async def get_all_strategies_metadata() -> Dict:
    """
    Get metadata about all 17 strategies
    Returns strategy names, categories, descriptions
    Useful for frontend to display strategy cards
    """
    try:
        import json
        
        # Load strategy registry
        with open("/home/parth-ratnaparkhi/Desktop/dedux/backend/advisory/strategy_registry.json", "r") as f:
            registry = json.load(f)
        
        strategies = []
        for strategy_id, info in registry["strategies"].items():
            strategies.append({
                "strategy_id": strategy_id,
                "name": info["name"],
                "category": info["category"],
                "description": info["description"],
                "typical_savings_range": info.get("typical_savings_range", "₹10,000 - ₹1,00,000")
            })
        
        return {
            "status": "success",
            "data": {
                "total_strategies": len(strategies),
                "strategies": strategies
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error loading strategy metadata: {str(e)}"
        )
