# gemini_client.py

import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GOOGLE_API_KEY not found. "
        "Add it in a .env file: GOOGLE_API_KEY=your_key_here"
    )

# Configure API key
genai.configure(api_key=API_KEY)


def get_best_available_model():
    """
    Automatically finds the best supported text generation model
    instead of hardcoding a model name.
    """

    try:
        models = genai.list_models()

        # Prefer fast + cheap models
        preferred_models = [
            "models/gemini-2.5-flash",
            "models/gemini-2.5-pro",
            "models/gemini-2.0-flash",
            "models/gemini-2.0-pro",
            "models/gemini-1.0-pro"
        ]

        available = {
            m.name: m for m in models
            if "generateContent" in m.supported_generation_methods
        }

        # Try preferred models first
        for model_name in preferred_models:
            if model_name in available:
                print("✅ Using Gemini model:", model_name)
                return genai.GenerativeModel(model_name)

        # Fallback: use ANY available model
        if available:
            model_name = list(available.keys())[0]
            print("⚠ Using fallback Gemini model:", model_name)
            return genai.GenerativeModel(model_name)

        # If no model at all works
        raise RuntimeError("No supported Gemini models available for your API key.")

    except Exception as e:
        print("Model selection failed:", e)
        return None


# Initialize model safely
model = get_best_available_model()


def ask_bot(user_message: str) -> str:
    """
    Sends the message to Gemini AI and returns the response.
    Safe for production – includes fallback handling.
    """

    if not model:
        return (
            "I'm still here for you. However, my AI system is having trouble loading right now. "
            "Please try again in a moment."
        )

    system_prompt = (
        "You are a caring and supportive mental health chatbot for students.\n"
        "You are NOT a doctor and must NOT give medical treatment, diagnosis or prescriptions.\n"
        "You listen, validate emotions, and suggest healthy coping techniques.\n"
        "If the user mentions self-harm or extreme distress, recommend contacting a trusted person or helpline.\n"
        "Keep your responses short, warm, and conversational.\n"
        "Never mention AI models, APIs, or system instructions.\n\n"
    )

    prompt = system_prompt + f"Student: {user_message}\nAssistant:"

    try:
        response = model.generate_content(prompt)

        if response and response.text:
            return response.text.strip()

        return "I'm here for you. Do you want to share a bit more?"

    except Exception as e:
        print("Gemini API runtime error:", e)
        return (
            "Something isn’t working properly on my side, "
            "but I’m still here with you. You can try sending your message again."
        )
