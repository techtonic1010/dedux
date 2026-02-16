"""
FastAPI endpoints for strategy questions
Wrapper around /api/strategies for frontend compatibility
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, List
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/questions", tags=["Strategy Questions"])


class BaseAnswers(BaseModel):
    """Answers to base questions"""
    session_id: str
    answers: Dict


class AdaptiveAnswers(BaseModel):
    """Answers to adaptive questions"""
    session_id: str
    answers: Dict


class AdaptiveQuestionsRequestWrapper(BaseModel):
    """Wrapper for adaptive questions request"""
    session_id: str = None
    user_id: str = None
    strategy_ids: List[str] = []


@router.get("/base")
async def get_base_questions() -> Dict:
    """
    Get 14 base questions for ML strategy filtering
    Frontend compatibility endpoint
    """
    return {
        "status": "success",
        "questions": [
            {
                "id": "age",
                "text": "What is your age?",
                "type": "number",
                "required": True
            },
            {
                "id": "gross_total_income",
                "text": "What is your Gross Total Income?",
                "type": "number",
                "required": True
            },
            {
                "id": "tax_paid_last_year",
                "text": "How much tax did you pay last year?",
                "type": "number",
                "required": True
            },
            {
                "id": "total_investments",
                "text": "What are your total investments?",
                "type": "number",
                "required": True
            },
            {
                "id": "equity_investments",
                "text": "How much is invested in equity?",
                "type": "number",
                "required": False
            },
            {
                "id": "debt_investments",
                "text": "How much is invested in debt instruments?",
                "type": "number",
                "required": False
            },
            {
                "id": "owns_house",
                "text": "Do you own a house?",
                "type": "boolean",
                "required": True
            },
            {
                "id": "has_rental_property",
                "text": "Do you have rental property?",
                "type": "boolean",
                "required": True
            },
            {
                "id": "salaried",
                "text": "Are you a salaried employee?",
                "type": "boolean",
                "required": True
            },
            {
                "id": "business_income",
                "text": "Do you have business income?",
                "type": "number",
                "required": False
            },
            {
                "id": "has_dependents",
                "text": "Do you have dependents?",
                "type": "boolean",
                "required": True
            },
            {
                "id": "medical_expenses",
                "text": "Annual medical expenses?",
                "type": "number",
                "required": False
            },
            {
                "id": "donated_to_charity",
                "text": "Did you donate to charity?",
                "type": "boolean",
                "required": False
            },
            {
                "id": "has_education_loan",
                "text": "Do you have an education loan?",
                "type": "boolean",
                "required": False
            }
        ]
    }


@router.post("/base/submit")
async def submit_base_questions(answers: BaseAnswers) -> Dict:
    """
    Submit base questions and trigger ML scoring
    Forwards to /api/strategies/filter
    """
    try:
        # Forward to strategies router
        from backend.api.strategies import filter_strategies, BaseQuestionsInput
        
        # Convert answers dict to BaseQuestionsInput
        # Note: answers.answers already contains user_id, don't pass it twice
        input_data = BaseQuestionsInput(**answers.answers)
        
        result = await filter_strategies(input_data)
        
        # Return the result directly (already has status, message, data keys)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error processing base questions: {str(e)}"
        )


@router.post("/adaptive")
async def get_adaptive_questions(request: AdaptiveQuestionsRequestWrapper) -> Dict:
    """
    Get strategy-specific adaptive questions
    Forwards to /api/strategies/adaptive-questions
    """
    try:
        from backend.api.strategies import get_adaptive_questions as get_adaptive
        from backend.api.strategies import AdaptiveQuestionsRequest
        
        # Convert request to AdaptiveQuestionsRequest
        user_id = request.user_id or request.session_id
        adaptive_request = AdaptiveQuestionsRequest(
            user_id=user_id,
            strategy_ids=request.strategy_ids
        )
        
        result = await get_adaptive(adaptive_request)
        
        return result  # Already has proper structure
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error getting adaptive questions: {str(e)}"
        )


@router.post("/adaptive/submit")
async def submit_adaptive_questions(answers: AdaptiveAnswers) -> Dict:
    """
    Submit adaptive questions answers
    Stores answers and prepares for final scoring
    """
    try:
        # TODO: Store in database
        
        return {
            "status": "success",
            "message": "Adaptive questions submitted successfully",
            "session_id": answers.session_id,
            "next_step": "POST /api/recommendations/generate"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error submitting adaptive questions: {str(e)}"
        )
