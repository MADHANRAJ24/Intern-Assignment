import openai
from database import get_settings
from typing import List, Dict

async def generate_study_plan(performance_data: List[Dict]):
    """
    Generates a 3-step personalized study plan using OpenAI.
    Performance data contains list of dicts with {topic, difficulty, is_correct}
    """
    settings = get_settings()
    if not settings.openai_api_key:
        return {
            "summary": "AI Study Plan unavailable: OpenAI API Key not configured.",
            "steps": [
                "Review the topics you missed in the test.",
                "Practice questions at your current difficulty level.",
                "Consult GRE prep materials for your weak areas."
            ]
        }

    client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    
    # Process performance data
    weaknesses = {}
    for entry in performance_data:
        topic = entry.get("topic", "General")
        if not entry.get("is_correct"):
            weaknesses[topic] = weaknesses.get(topic, 0) + 1
    
    missed_topics = [t for t, count in weaknesses.items() if count > 0]
    
    prompt = f"""
    A student just finished an adaptive GRE diagnostic test.
    Performance Data:
    - Topics missed: {', '.join(missed_topics) if missed_topics else 'None specific'}
    - Average difficulty reached: {sum([d['difficulty'] for d in performance_data])/len(performance_data) if performance_data else 0.5}
    
    Based on this, generate a professional, encouraging 3-step study plan to help them improve.
    Format the response as:
    Summary: [A brief overview of their performance]
    Step 1: [Specific action item]
    Step 2: [Specific action item]
    Step 3: [Specific action item]
    """

    try:
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}]
        )
        content = response.choices[0].message.content
        
        # Simplified parsing for the response
        lines = content.strip().split('\n')
        summary = ""
        steps = []
        for line in lines:
            if line.startswith("Summary:"):
                summary = line.replace("Summary:", "").strip()
            elif line.startswith("Step"):
                steps.append(line.split(":", 1)[1].strip())
        
        return {"summary": summary, "steps": steps}
    except Exception as e:
        return {"error": f"Failed to generate study plan: {str(e)}"}
