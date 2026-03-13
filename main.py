from fastapi import FastAPI, HTTPException, Depends
from typing import List, Optional
from datetime import datetime
import uuid
from bson import ObjectId

from database import connect_to_mongo, close_mongo_connection, get_db
from models import Question, UserSession, Response
from engine import update_ability_score, select_next_question_difficulty
from ai_insights import generate_study_plan

app = FastAPI(title="Adaptive Diagnostic Engine")

@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

@app.post("/start-session", response_model=UserSession)
async def start_session(user_id: str):
    db = get_db()
    session = UserSession(
        user_id=user_id,
        ability_score=0.5,
        responses=[],
        status="active"
    )
    session_dict = session.model_dump(by_alias=True)
    if "_id" in session_dict and session_dict["_id"] is None:
        del session_dict["_id"]
    
    result = await db.user_sessions.insert_one(session_dict)
    session.id = str(result.inserted_id)
    return session

@app.get("/next-question/{session_id}", response_model=Question)
async def get_next_question(session_id: str):
    db = get_db()
    session_doc = await db.user_sessions.find_one({"_id": ObjectId(session_id)})
    if not session_doc:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = UserSession(**session_doc)
    
    if session.status != "active":
        raise HTTPException(status_code=400, detail="Session is already completed")

    # Determine target difficulty
    last_correct = None
    if session.responses:
        last_correct = session.responses[-1].is_correct
    
    target_difficulty = select_next_question_difficulty(session.ability_score, last_correct)
    
    # Exclude already answered questions
    answered_ids = [r.question_id for r in session.responses]
    
    # Find question with closest difficulty
    pipeline = [
        {"$match": {"_id": {"$nin": [ObjectId(qid) if ObjectId.is_valid(qid) else qid for qid in answered_ids]}}},
        {"$set": {"diffFromTarget": {"$abs": {"$subtract": ["$difficulty", target_difficulty]}}}},
        {"$sort": {"diffFromTarget": 1}},
        {"$limit": 1}
    ]
    
    cursor = db.questions.aggregate(pipeline)
    questions = await cursor.to_list(length=1)
    
    if not questions:
        raise HTTPException(status_code=404, detail="No more questions available")
    
    question = questions[0]
    question["_id"] = str(question["_id"])
    return Question(**question)

@app.post("/submit-answer/{session_id}")
async def submit_answer(session_id: str, question_id: str, selected_answer: str):
    db = get_db()
    session_doc = await db.user_sessions.find_one({"_id": ObjectId(session_id)})
    if not session_doc:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = UserSession(**session_doc)
    
    if session.status != "active":
        raise HTTPException(status_code=400, detail="Session is completed")

    question_doc = await db.questions.find_one({"_id": ObjectId(question_id)})
    if not question_doc:
        raise HTTPException(status_code=404, detail="Question not found")
    
    is_correct = (question_doc["correct_answer"] == selected_answer)
    
    # Create response
    response = Response(
        question_id=question_id,
        selected_answer=selected_answer,
        is_correct=is_correct,
        difficulty=question_doc["difficulty"]
    )
    
    # Update session
    session.responses.append(response)
    
    # Update ability score using IRT
    history = [(r.difficulty, r.is_correct) for r in session.responses]
    new_ability = update_ability_score(session.ability_score, history)
    session.ability_score = new_ability
    
    # Check if session should end (e.g., after 10 questions)
    if len(session.responses) >= 10:
        session.status = "completed"
        session.end_time = datetime.utcnow()
    
    # Save back to DB
    update_data = session.model_dump(by_alias=True)
    if "_id" in update_data:
        del update_data["_id"]
        
    await db.user_sessions.replace_one({"_id": ObjectId(session_id)}, update_data)
    
    return {
        "is_correct": is_correct,
        "correct_answer": question_doc["correct_answer"],
        "new_ability_score": new_ability,
        "session_status": session.status,
        "questions_answered": len(session.responses)
    }

@app.get("/session-report/{session_id}")
async def get_session_report(session_id: str):
    db = get_db()
    session_doc = await db.user_sessions.find_one({"_id": ObjectId(session_id)})
    if not session_doc:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = UserSession(**session_doc)
    
    # Gather topics for AI
    performance_data = []
    for r in session.responses:
        q = await db.questions.find_one({"_id": ObjectId(r.question_id)})
        performance_data.append({
            "topic": q["topic"],
            "difficulty": r.difficulty,
            "is_correct": r.is_correct
        })
    
    study_plan = await generate_study_plan(performance_data)
    
    return {
        "user_id": session.user_id,
        "final_ability_score": session.ability_score,
        "questions_attempted": len(session.responses),
        "correct_answers": sum(1 for r in session.responses if r.is_correct),
        "study_plan": study_plan
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
