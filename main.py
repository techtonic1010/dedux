"""
DEDUX - AI-Powered Tax Optimization Platform
Main FastAPI application with all API endpoints
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
from typing import Dict

# Import all routers
from backend.api.income import router as income_router
from backend.api.deductions import router as deductions_router
from backend.api.deductions_new import router as deductions_new_router
from backend.api.questions import router as questions_router
from backend.api.strategies import router as strategies_router
from backend.api.recommendations import router as recommendations_router
from backend.api.tax import router as tax_router


# Initialize FastAPI app
app = FastAPI(
    title="DEDUX Tax Optimization API",
    description="AI-powered tax planning with ML strategy recommendations and rule-based deduction calculation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with specific frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Include all routers
app.include_router(income_router)
app.include_router(deductions_router)
app.include_router(deductions_new_router)  # New Regime deductions
app.include_router(questions_router)
app.include_router(strategies_router)
app.include_router(recommendations_router)
app.include_router(tax_router)


# Root endpoint
@app.get("/")
async def root() -> Dict:
    """API root - welcome message and available endpoints"""
    return {
        "message": "Welcome to DEDUX Tax Optimization API",
        "version": "1.0.0",
        "documentation": "/docs",
        "components": {
            "income_disclosure": "POST /api/income/submit",
            "deductions_calculation": "POST /api/deductions/submit",
            "ml_strategy_scoring": "POST /api/strategies/filter",
            "recommendations": "POST /api/recommendations/generate",
            "tax_calculation": "POST /api/tax/calculate"
        },
        "status": "operational"
    }


# Health check endpoint
@app.get("/api/health")
async def health_check() -> Dict:
    """
    Health check for monitoring
    Verifies all components are operational
    """
    try:
        # Check if ML models are accessible
        import os
        models_path = "/home/parth-ratnaparkhi/Desktop/dedux/backend/extraction/models"
        models_exist = os.path.exists(models_path)
        model_count = len([f for f in os.listdir(models_path) if f.endswith('.pkl')]) if models_exist else 0
        
        # Check if config files are accessible
        config_path = "/home/parth-ratnaparkhi/Desktop/dedux/backend/tax_engine/config"
        configs_exist = os.path.exists(config_path)
        
        # Check if advisory configs are accessible
        advisory_path = "/home/parth-ratnaparkhi/Desktop/dedux/backend/advisory"
        advisory_exists = os.path.exists(advisory_path)
        
        health_status = {
            "status": "healthy" if (models_exist and configs_exist and advisory_exists) else "degraded",
            "timestamp": time.time(),
            "components": {
                "ml_models": {
                    "status": "ok" if models_exist else "error",
                    "models_loaded": model_count,
                    "expected": 17
                },
                "rule_engine": {
                    "status": "ok" if configs_exist else "error",
                    "message": "Tax calculation engine operational"
                },
                "advisory_system": {
                    "status": "ok" if advisory_exists else "error",
                    "message": "CA advisory system operational"
                }
            }
        }
        
        return health_status
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Health check failed: {str(e)}"
        }


# API version endpoint
@app.get("/api/version")
async def get_version() -> Dict:
    """
    Get API version and capabilities
    """
    return {
        "api_version": "1.0.0",
        "financial_year": "2024-25",
        "supported_features": {
            "income_disclosure": {
                "sources": ["salary", "house_property", "capital_gains", "other_sources"],
                "status": "active"
            },
            "deductions": {
                "sections_supported": 43,
                "key_sections": ["80C", "80D", "80CCD1B", "80E", "80G", "80TTA", "80TTB"],
                "status": "active"
            },
            "ml_strategies": {
                "total_strategies": 17,
                "categories": ["capital_gains", "deductions", "investments", "restructuring"],
                "ml_models": "XGBoost",
                "status": "active"
            },
            "tax_calculation": {
                "regimes": ["old_regime", "new_regime"],
                "comparison": True,
                "recommendation": True,
                "status": "active"
            },
            "recommendations": {
                "implementation_plans": True,
                "ca_quality": True,
                "personalized": True,
                "status": "active"
            }
        },
        "ml_model_info": {
            "algorithm": "XGBoost Classifier",
            "training_samples": 200,
            "confidence_threshold": 0.10,
            "applicability_thresholds": [0.4, 0.2, 0.1]
        }
    }


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": "Endpoint not found",
            "path": str(request.url),
            "available_endpoints": "/docs"
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """Handle 500 errors"""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server error",
            "detail": "Please contact support if the issue persists"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
