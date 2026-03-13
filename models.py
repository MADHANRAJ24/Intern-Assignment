from datetime import datetime
from typing import List, Optional, Dict
from pydantic import BaseModel, Field, ConfigDict

class Question(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    text: str
    options: List[str]
    correct_answer: str
    difficulty: float = Field(..., ge=0.1, le=1.0)
    topic: str
    tags: List[str]
    explanation: Optional[str] = None

    model_config = ConfigDict(populate_by_name=True)

class Response(BaseModel):
    question_id: str
    selected_answer: str
    is_correct: bool
    difficulty: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class UserSession(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    ability_score: float = 0.5
    responses: List[Response] = []
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    status: str = "active"  # active, completed

    model_config = ConfigDict(populate_by_name=True)
