import os
import httpx
from gtts import gTTS

class SpatialRAG:
    """
    Retrieval-Augmented Generation Service for generating localized audio scripts.
    Now uses Ollama and gTTS for real audio generation.
    """
    
    def __init__(self):
        # Ensure the static audio directory exists
        os.makedirs("static/audio", exist_ok=True)
    
    def generate_audio_script(self, location_name: str, verified_facts: str) -> str:
        """
        Generates a historically accurate audio script for a location using Ollama (phi3 model).
        """
        url = "http://localhost:11434/api/generate"
        prompt = f"Context: {verified_facts}. You are an expert Sri Lankan historian. Based STRICTLY on this context, write a detailed and captivating 4 to 5 sentence audio guide script for {location_name}. You MUST include specific historical dates, key architectural features, and the cultural significance mentioned in the context. Do not invent any geographic locations or facts."
        payload = {
            "model": "phi3",
            "prompt": prompt,
            "stream": False
        }
        
        try:
            # We use a longer timeout as LLM generation might take time
            response = httpx.post(url, json=payload, timeout=60.0)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
        except Exception as e:
            # Fallback for errors
            return f"Welcome to {location_name}. We are currently experiencing issues generating the audio guide. Please try again later."

    def generate_audio_file(self, text: str, location_name: str) -> str:
        """
        Converts text to speech using gTTS and saves as MP3.
        Returns the relative URL to the audio file.
        """
        filename = location_name.lower().replace(" ", "_") + ".mp3"
        filepath = os.path.join("static", "audio", filename)
        
        tts = gTTS(text=text, lang='en')
        tts.save(filepath)
        
        return f"/static/audio/{filename}"
