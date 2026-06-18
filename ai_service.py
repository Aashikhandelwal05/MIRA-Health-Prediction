import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv()

def generate_remarks(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    """
    Generates health assessment remarks using Google's Gemini API based on blood test results.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY environment variable is missing.")
        return "Assessment unavailable. Consult a physician."

    try:
        # Configure the generative AI client
        genai.configure(api_key=api_key)
        
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        prompt = (
            f"Patient blood test: Glucose {glucose} mg/dL, Haemoglobin {haemoglobin} g/dL, Cholesterol {cholesterol} mg/dL. "
            f"Return JSON only with keys: potential_conditions (list), risk_level (Low/Medium/High), recommendation (1 sentence). "
            f"No markdown, no explanation, just raw JSON."
        )
        
        response = model.generate_content(prompt)
        
        text = response.text.strip()
        
        # Robustly extract JSON substring
        start_idx = text.find("{")
        end_idx = text.rfind("}")
        if start_idx != -1 and end_idx != -1:
            text = text[start_idx:end_idx + 1]
            
        data = json.loads(text)
        potential_conditions = data.get("potential_conditions", [])
        risk_level = data.get("risk_level", "Unknown")
        recommendation = data.get("recommendation", "")
        
        conditions_str = ", ".join(potential_conditions) if potential_conditions else "None detected"
        
        return f"Risk: {risk_level} | {conditions_str} | {recommendation}"
        
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return "Assessment unavailable. Consult a physician."
