import asyncio
import motor.motor_asyncio # type: ignore
from models import Question
from database import get_settings

QUESTIONS = [
    # Quantitative Reasoning (Algebra)
    {
        "text": "If x + 3 = 10, what is the value of x^2?",
        "options": ["49", "100", "7", "13"],
        "correct_answer": "49",
        "difficulty": 0.2,
        "topic": "Algebra",
        "tags": ["Math", "Basic"],
        "explanation": "x = 10 - 3 = 7. Thus x^2 = 49."
    },
    {
        "text": "Solve for x: 3x - 5 = 16.",
        "options": ["7", "10", "5", "6"],
        "correct_answer": "7",
        "difficulty": 0.3,
        "topic": "Algebra",
        "tags": ["Math", "Equation"],
        "explanation": "3x = 21, so x = 7."
    },
    {
        "text": "If f(x) = x^2 - 2x + 1, what is f(3)?",
        "options": ["4", "9", "1", "0"],
        "correct_answer": "4",
        "difficulty": 0.4,
        "topic": "Algebra",
        "tags": ["Math", "Functions"],
        "explanation": "f(3) = 3^2 - 2(3) + 1 = 9 - 6 + 1 = 4."
    },
    # Verbal Reasoning (Vocabulary)
    {
        "text": "Choose the word most nearly opposite in meaning to 'Ephemeral'.",
        "options": ["Eternal", "Brief", "Short-lived", "Weak"],
        "correct_answer": "Eternal",
        "difficulty": 0.5,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Antonym"],
        "explanation": "Ephemeral means short-lived; Eternal means lasting forever."
    },
    {
        "text": "Which word is a synonym for 'Meticulous'?",
        "options": ["Careful", "Messy", "Careless", "Fast"],
        "correct_answer": "Careful",
        "difficulty": 0.6,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Synonym"],
        "explanation": "Meticulous means showing great attention to detail; very careful and precise."
    },
    # More Algebra
    {
        "text": "A line passes through (1, 2) and (3, 6). What is its slope?",
        "options": ["2", "3", "1", "4"],
        "correct_answer": "2",
        "difficulty": 0.5,
        "topic": "Algebra",
        "tags": ["Math", "Coordinate Geometry"],
        "explanation": "Slope = (6-2)/(3-1) = 4/2 = 2."
    },
    {
        "text": "What is the value of x if log2(x) = 5?",
        "options": ["32", "10", "25", "64"],
        "correct_answer": "32",
        "difficulty": 0.7,
        "topic": "Algebra",
        "tags": ["Math", "Logarithms"],
        "explanation": "log2(x) = 5 means x = 2^5 = 32."
    },
    # Vocabulary
    {
        "text": "The scientist's results were ________, leaving no room for doubt.",
        "options": ["Inconvertible", "Ambiguous", "Equivocal", "Dubious"],
        "correct_answer": "Inconvertible",
        "difficulty": 0.8,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Sentence Completion"],
        "explanation": "Inconvertible means not able to be denied or disputed."
    },
    {
        "text": "What is the synonym of 'Lethargic'?",
        "options": ["Sluggish", "Energetic", "Active", "Fast"],
        "correct_answer": "Sluggish",
        "difficulty": 0.4,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Synonym"],
        "explanation": "Lethargic means affected by lethargy; sluggish and apathetic."
    },
    {
        "text": "What is the antonym of 'Benevolent'?",
        "options": ["Malevolent", "Kind", "Generous", "Friendly"],
        "correct_answer": "Malevolent",
        "difficulty": 0.5,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Antonym"],
        "explanation": "Benevolent means kind and well-meaning; Malevolent means having or showing a wish to do evil to others."
    },
    # Geometry
    {
        "text": "What is the area of a circle with a radius of 7? (Use pi = 22/7)",
        "options": ["154", "44", "49", "98"],
        "correct_answer": "154",
        "difficulty": 0.4,
        "topic": "Geometry",
        "tags": ["Math", "Circle"],
        "explanation": "Area = pi * r^2 = (22/7) * 7 * 7 = 154."
    },
    {
        "text": "In a right triangle, if the legs are 3 and 4, what is the hypotenuse?",
        "options": ["5", "7", "12", "25"],
        "correct_answer": "5",
        "difficulty": 0.3,
        "topic": "Geometry",
        "tags": ["Math", "Triangle"],
        "explanation": "3^2 + 4^2 = 9 + 16 = 25. Hypotenuse = sqrt(25) = 5."
    },
    {
        "text": "Sum of interior angles of a pentagon is?",
        "options": ["540", "360", "720", "180"],
        "correct_answer": "540",
        "difficulty": 0.6,
        "topic": "Geometry",
        "tags": ["Math", "Polygons"],
        "explanation": "(n-2)*180 = (5-2)*180 = 540."
    },
    # Probability
    {
        "text": "A bag has 3 red and 2 blue balls. Probability of picking a red ball is?",
        "options": ["0.6", "0.4", "0.5", "1.0"],
        "correct_answer": "0.6",
        "difficulty": 0.3,
        "topic": "Probability",
        "tags": ["Math", "Basic"],
        "explanation": "3 / (3+2) = 3/5 = 0.6."
    },
    {
        "text": "Two dice are rolled. What is the probability of getting a sum of 7?",
        "options": ["1/6", "1/12", "1/36", "1/2"],
        "correct_answer": "1/6",
        "difficulty": 0.8,
        "topic": "Probability",
        "tags": ["Math", "Intermediate"],
        "explanation": "Total outcomes = 36. Outcomes with sum 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1) = 6. P = 6/36 = 1/6."
    },
    # Advanced Algebra
    {
        "text": "Find 'k' if the quadratic equation x^2 - kx + 4 = 0 has equal roots.",
        "options": ["4", "2", "8", "6"],
        "correct_answer": "4",
        "difficulty": 0.7,
        "topic": "Algebra",
        "tags": ["Math", "Quadratic"],
        "explanation": "For equal roots, Discriminant = 0. b^2 - 4ac = 0 => k^2 - 16 = 0 => k = 4 (or -4)."
    },
    # Advanced Vocabulary
    {
        "text": "The speaker's ________ tone alienated the audience.",
        "options": ["Supercilious", "Amicable", "Cordial", "Gregarious"],
        "correct_answer": "Supercilious",
        "difficulty": 0.9,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Sophisticated"],
        "explanation": "Supercilious means behaving or looking as though one thinks one is superior to others."
    },
    {
        "text": "Meaning of 'Abstemious'?",
        "options": ["Moderate", "Excessive", "Greedy", "Hungry"],
        "correct_answer": "Moderate",
        "difficulty": 0.8,
        "topic": "Vocabulary",
        "tags": ["Verbal", "Antonym"],
        "explanation": "Abstemious means not self-indulgent, especially when eating and drinking."
    },
    # Data Interpretation
    {
        "text": "If 20% of a number is 40, what is 30% of that number?",
        "options": ["60", "200", "50", "80"],
        "correct_answer": "60",
        "difficulty": 0.4,
        "topic": "Arithmetic",
        "tags": ["Math", "Percentage"],
        "explanation": "0.2x = 40 => x = 200. 0.3 * 200 = 60."
    },
    {
        "text": "What is the average of 12, 15, 18, 21, and 24?",
        "options": ["18", "17", "19", "20"],
        "correct_answer": "18",
        "difficulty": 0.2,
        "topic": "Arithmetic",
        "tags": ["Math", "Average"],
        "explanation": "(12+15+18+21+24)/5 = 90/5 = 18."
    }
]

async def seed_db():
    settings = get_settings()
    client = motor.motor_asyncio.AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.database_name]
    collection = db["questions"]
    
    # Clear existing questions
    await collection.delete_many({})
    
    # Insert new questions
    await collection.insert_many(QUESTIONS)
    print(f"Successfully seeded {len(QUESTIONS)} questions.")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_db())
