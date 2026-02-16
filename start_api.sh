#!/bin/bash
# Quick start script for DEDUX API
# Run from project root: ./start_api.sh

echo "🚀 Starting DEDUX Tax Optimization API..."
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found at .venv/"
    echo "Please create it first: python3 -m venv .venv"
    exit 1
fi

# Activate virtual environment
echo "✅ Activating virtual environment..."
source .venv/bin/activate

# Install FastAPI dependencies if not already installed
echo "📦 Checking FastAPI dependencies..."
pip install -q fastapi uvicorn pydantic python-multipart 2>/dev/null || {
    echo "Installing FastAPI dependencies..."
    pip install -r requirements-api.txt
}

# Check if all required backend modules exist
echo "🔍 Verifying backend modules..."
REQUIRED_MODULES=(
    "backend/api/income.py"
    "backend/api/deductions.py"
    "backend/api/strategies.py"
    "backend/api/recommendations.py"
    "backend/api/tax.py"
    "backend/tax_engine/rules/engine.py"
    "backend/advisory/feature_builder.py"
)

for module in "${REQUIRED_MODULES[@]}"; do
    if [ ! -f "$module" ]; then
        echo "❌ Missing module: $module"
        exit 1
    fi
done

echo "✅ All modules present"
echo ""
echo "🎯 Starting API server..."
echo "   - API: http://localhost:8000"
echo "   - Docs: http://localhost:8000/docs"
echo "   - Health: http://localhost:8000/api/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the API server
python main.py
