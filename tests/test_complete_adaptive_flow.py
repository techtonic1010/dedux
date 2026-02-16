"""
Test Complete Adaptive Questions → ML Scoring Flow
Tests the 3-phase architecture:
1. Deterministic filtering (base questions → enabled strategies)
2. Adaptive questions (strategy-specific data collection)
3. ML scoring (complete features → probability scores)
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/strategies"

def test_phase_1_filter():
    """Phase 1: Deterministic filtering based on base questions"""
    print("\n" + "="*60)
    print("PHASE 1: Deterministic Filtering")
    print("="*60)
    
    # Simulate user profile with base question answers
    # Use field names from UserProfile model in strategies.py
    payload = {
        "user_id": "test_user_001",
        "equity_holdings": True,
        "married": True,
        "salaried_employee": True,
        "parents_exist": True,
        "home_loan": False,
        "donations": True,
        "senior_citizen": False,
        "business_income": False
    }
    
    print(f"\n📋 Input Profile: {len(payload)-1} base questions answered")
    print(json.dumps(payload, indent=2))
    
    response = requests.post(f"{BASE_URL}/filter", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        enabled = data["data"].get("all_strategies", [])  # Use all_strategies key
        print(f"\n✅ Deterministic Filter Success")
        print(f"   Enabled Strategies: {len(enabled)}")
        for s in enabled:
            print(f"   - {s['strategy_id']}: {s['strategy_name']}")
        return enabled
    else:
        print(f"\n❌ Filter Failed: {response.status_code}")
        print(response.text)
        return []

def test_phase_2_adaptive_questions(enabled_strategies):
    """Phase 2: Get adaptive questions for enabled strategies"""
    print("\n" + "="*60)
    print("PHASE 2: Adaptive Questions")
    print("="*60)
    
    if not enabled_strategies:
        print("❌ No strategies to get questions for")
        return None
    
    strategy_ids = [s["strategy_id"] for s in enabled_strategies[:3]]  # Test with first 3
    
    payload = {
        "user_id": "test_user_001",
        "strategy_ids": strategy_ids
    }
    
    print(f"\n📋 Requesting questions for {len(strategy_ids)} strategies:")
    for sid in strategy_ids:
        print(f"   - {sid}")
    
    response = requests.post(f"{BASE_URL}/adaptive-questions", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        questions = data["data"]["strategy_questions"]
        total = data["data"]["total_questions"]
        print(f"\n✅ Adaptive Questions Retrieved")
        print(f"   Total Questions: {total}")
        
        for strategy_id, qs in questions.items():
            print(f"\n   Strategy: {strategy_id}")
            print(f"   Questions: {len(qs)}")
            for q in qs[:2]:  # Show first 2 questions
                qid = q.get('question_id', q.get('id', 'unknown'))
                qtext = q.get('question_text', q.get('text', 'unknown'))
                print(f"      - {qid}: {qtext[:60]}...")
        
        return questions
    else:
        print(f"\n❌ Adaptive Questions Failed: {response.status_code}")
        print(response.text)
        return None

def test_phase_3_ml_scoring(questions_data):
    """Phase 3: ML scoring with complete features"""
    print("\n" + "="*60)
    print("PHASE 3: ML Scoring with Complete Features")
    print("="*60)
    
    if not questions_data:
        print("❌ No questions data to create answers from")
        return
    
    # Simulate user answers to adaptive questions
    strategy_answers = {}
    
    for strategy_id, questions in questions_data.items():
        answers = {}
        for q in questions:
            qid = q.get('question_id', q.get('id', 'unknown'))
            qtype = q.get('question_type', q.get('type', 'unknown'))
            
            # Simulate realistic answers based on question type
            if qtype == "boolean":
                answers[qid] = True
            elif qtype == "numeric":
                # Simulate realistic numeric values based on question ID
                if "amount" in qid or "income" in qid:
                    answers[qid] = 100000
                elif "age" in qid:
                    answers[qid] = 65
                elif "days" in qid:
                    answers[qid] = 400
                elif "percent" in qid:
                    answers[qid] = 10
                elif "year" in qid:
                    answers[qid] = 2015
                else:
                    answers[qid] = 50000
            else:
                answers[qid] = "option_1"
        
        strategy_answers[strategy_id] = answers
    
    # Include base answers from Phase 1
    base_answers = {
        "equity_holdings": True,
        "married": True,
        "salaried_employee": True,
        "parents_exist": True,
        "home_loan": False,
        "donations": True,
        "senior_citizen": False
    }
    
    payload = {
        "user_id": "test_user_001",
        "base_answers": base_answers,
        "strategy_answers": strategy_answers
    }
    
    print(f"\n📋 Submitting answers for {len(strategy_answers)} strategies")
    print(f"   Base answers: {len(base_answers)}")
    print(f"   Strategy-specific answers:")
    for sid, ans in strategy_answers.items():
        print(f"      - {sid}: {len(ans)} answers")
    
    response = requests.post(f"{BASE_URL}/score", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ ML Scoring Complete")
        print(f"\n🎯 Top 4 Strategies:")
        
        for i, strategy in enumerate(data["data"]["top_4_strategies"], 1):
            print(f"\n   {i}. {strategy['strategy_name']} ({strategy['strategy_id']})")
            print(f"      Probability: {strategy['probability']:.1%}")
            print(f"      Confidence: {strategy['confidence']}")
            if "error" in strategy:
                print(f"      ⚠️ Error: {strategy['error']}")
        
        print(f"\n📊 All Strategy Scores:")
        all_scores = data["data"]["all_scores"]
        if isinstance(all_scores, list):
            for score_entry in all_scores:
                strategy_id = score_entry.get("strategy_id", "unknown")
                prob = score_entry.get("probability", "N/A")
                if isinstance(prob, float):
                    print(f"   - {strategy_id}: {prob:.1%}")
                else:
                    print(f"   - {strategy_id}: {prob}")
        else:
            for strategy_id, score_info in all_scores.items():
                prob = score_info.get("probability", score_info.get("error", "N/A"))
                if isinstance(prob, float):
                    print(f"   - {strategy_id}: {prob:.1%}")
                else:
                    print(f"   - {strategy_id}: {prob}")
        
        return data
    else:
        print(f"\n❌ ML Scoring Failed: {response.status_code}")
        print(response.text)
        return None


def main():
    print("\n" + "="*60)
    print("TESTING COMPLETE ADAPTIVE ML SCORING PIPELINE")
    print("="*60)
    print("Testing 3-phase architecture:")
    print("  Phase 1: Base questions → Deterministic filtering")
    print("  Phase 2: Adaptive questions → Strategy-specific data")
    print("  Phase 3: Complete features → ML probability scores")
    
    try:
        # Phase 1: Filter
        enabled_strategies = test_phase_1_filter()
        if not enabled_strategies:
            print("\n❌ Test aborted: Phase 1 failed")
            return
        
        # Phase 2: Adaptive Questions
        questions_data = test_phase_2_adaptive_questions(enabled_strategies)
        if not questions_data:
            print("\n❌ Test aborted: Phase 2 failed")
            return
        
        # Phase 3: ML Scoring
        final_results = test_phase_3_ml_scoring(questions_data)
        if not final_results:
            print("\n❌ Test aborted: Phase 3 failed")
            return
        
        print("\n" + "="*60)
        print("✅ ALL PHASES COMPLETED SUCCESSFULLY")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error: Is the FastAPI server running?")
        print("   Run: cd /home/parth-ratnaparkhi/Desktop/dedux && uvicorn backend.api.main:app --reload")
    except Exception as e:
        print(f"\n❌ Test Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
