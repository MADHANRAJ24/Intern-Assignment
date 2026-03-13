# AI-Driven Adaptive Diagnostic Engine

This prototype determines a student's proficiency level by dynamically selecting GRE-style questions based on their previous answers using Item Response Theory (IRT).

## Tech Stack
- **Backend**: Python (FastAPI)
- **Database**: MongoDB (Local or Atlas)
- **AI**: OpenAI GPT-4o
- **Algorithm**: 1D Adaptive Logic with IRT (Maximum Likelihood Estimation)

## Features
1. **Adaptive Testing**: Questions are selected to match the user's estimated ability.
2. **IRT Integration**: Ability scores are updated after every response using a 3PL IRT model approach.
3. **AI Insights**: Generates a 3-step personalized study plan based on performance and missed topics.

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file based on `.env.example`:
```env
MONGODB_URL=your_mongodb_url
DATABASE_NAME=adaptive_testing
OPENAI_API_KEY=your_openai_api_key
```

### 3. Seed Database
Ensure MongoDB is running, then run:
```bash
python seed_data.py
```

### 4. Run the Server
```bash
uvicorn main:app --reload
```

## API Documentation
- `POST /start-session?user_id=NAME`: Initializes a new testing session. Returns `session_id`.
- `GET /next-question/{session_id}`: Fetches the next question based on current ability.
- `POST /submit-answer/{session_id}?question_id=ID&selected_answer=ANSWER`: Submits an answer and updates ability.
- `GET /session-report/{session_id}`: Provides final score and AI-generated study plan.

## Adaptive Algorithm Logic
The engine uses a **1-Parameter Logistic (1PL) / Rasch model** variant of IRT:
- **Starting Point**: Every user starts with an ability score of 0.5.
- **Selection**: Questions are filtered to find those with difficulty closest to the user's current ability $\theta$.
- **Update**: After each response, the ability score is recalculated using Maximum Likelihood Estimation (MLE) based on the history of question difficulties and correctness. This ensures the score converges to the student's true proficiency.

## AI Log
- **AI Usage**: I used Cursor/Claude to generate the initial FastAPI boilerplate and some of the more tedious parts of the IRT math (MLE optimization logic).
- **Challenges**: IRT normally requires a large dataset to "calibrate" question parameters. For this prototype, I assumed fixed discrimination and guessing parameters to focus on the 1D adaptive flow. Determining the best optimization bounds for MLE in a small-session environment was a balance between responsiveness and stability.
