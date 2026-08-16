import os
import re
from groq import Groq

class AIModerator:
    """
    Moderation Service for analyzing incoming crowdsourced submissions.
    """

    def __init__(self):
        # A simple hardcoded list of inappropriate or spam keywords for the MVP
        self.spam_keywords = ["spam", "buy now", "fake", "scam", "click here", "viagra", "casino"]
        
        # Groq client setup
        api_key = os.getenv("GROQ_API_KEY", "")
        try:
            self.groq_client = Groq(api_key=api_key)
        except Exception:
            self.groq_client = None

    def _is_gibberish(self, text: str) -> bool:
        """
        Check for gibberish using vowel-to-consonant ratio and repeated characters.
        """
        if len(text.strip()) < 5:
            return True
            
        # Check repeated characters > 4
        if re.search(r'(.)\1{4,}', text):
            return True
            
        # Vowel to consonant ratio
        vowels = sum(1 for c in text.lower() if c in 'aeiou')
        consonants = sum(1 for c in text.lower() if c in 'bcdfghjklmnpqrstvwxyz')
        
        if consonants > 0:
            ratio = vowels / consonants
            if ratio < 0.15:
                return True
                
        return False

    def _llm_validation(self, description: str) -> dict:
        """
        Validates if the description is a plausible tourism location in Sri Lanka using Groq LLM.
        """
        if not self.groq_client:
            return None
            
        prompt = (
            f"Analyze the following location description and determine if it is a plausible tourism location in Sri Lanka.\n"
            f"Description: '{description}'\n"
            f"Reply with exactly 'SAFE' if it is plausible, or 'REJECT' if it is spam, unrelated, or inappropriate."
        )
        
        try:
            chat_completion = self.groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model="llama3-8b-8192",
                temperature=0.0,
                max_tokens=10
            )
            result = chat_completion.choices[0].message.content.strip().upper()
            if "SAFE" in result:
                return {"is_safe": True, "confidence_score": 0.95}
            elif "REJECT" in result:
                return {"is_safe": False, "confidence_score": 0.95}
        except Exception:
            pass
            
        return None

    def analyze_submission(self, description: str) -> dict:
        """
        Runs NLP checks, gibberish detection, and Groq LLM validation.
        """
        if not description:
            return {"is_safe": True, "confidence_score": 1.0}

        # 1. Gibberish check
        if self._is_gibberish(description):
            return {"is_safe": False, "confidence_score": 0.99}

        desc_lower = description.lower()
        
        # 2. Local Spam Check
        for keyword in self.spam_keywords:
            if keyword in desc_lower:
                return {"is_safe": False, "confidence_score": 0.95}
        
        # 3. LLM Validation
        llm_result = self._llm_validation(description)
        if llm_result:
            return llm_result
            
        # Fallback
        return {"is_safe": True, "confidence_score": 0.85}
