import httpx
from thefuzz import process

class GeocodingService:
    def __init__(self):
        self.gazetteer = [
            "Ambalangoda", "Ampara", "Anuradhapura", "Avissawella", "Badulla", 
            "Balangoda", "Bandarawela", "Batticaloa", "Beruwala", "Chavakachcheri",
            "Chilaw", "Colombo", "Dambulla", "Dehiwala", "Dikwella", "Ella",
            "Embilipitiya", "Eravur", "Galle", "Gampaha", "Gampola", "Hambantota",
            "Haputale", "Hatton", "Hikkaduwa", "Horana", "Ja-Ela", "Jaffna",
            "Kadugannawa", "Kalmunai", "Kalutara", "Kandy", "Kattankudy", "Kegalle",
            "Kelaniya", "Kilinochchi", "Kinniya", "Kurunegala", "Mahiyanganaya",
            "Mannar", "Matale", "Matara", "Minuwangoda", "Mirissa", "Monaragala",
            "Moratuwa", "Mullaitivu", "Nawalapitiya", "Negombo", "Nuwara Eliya",
            "Panadura", "Peliyagoda", "Point Pedro", "Polonnaruwa", "Puttalam",
            "Ratnapura", "Sigiriya", "Tangalle", "Trincomalee", "Valvettithurai",
            "Vavuniya", "Wattala", "Weligama", "Wellawaya", "Ambuluwawa"
        ]
        self.base_url = "https://nominatim.openstreetmap.org/search"
        
    def resolve_location(self, name: str) -> dict:
        """
        Takes a free-text location name, applies fuzzy autocorrect if necessary,
        and geocodes using OpenStreetMap Nominatim.
        """
        # 1. Fuzzy match against the gazetteer
        match_result = process.extractOne(name, self.gazetteer)
        search_name = name
        suggested = False
        
        if match_result:
            best_match, score = match_result
            if score >= 60 and score < 100:
                search_name = best_match
                suggested = True
            elif score == 100:
                search_name = best_match
            
        # 2. Geocode using Nominatim
        params = {
            "q": search_name,
            "format": "json",
            "limit": 1,
            "countrycodes": "lk"
        }
        
        # User-Agent is required by Nominatim policy
        headers = {
            "User-Agent": "CeylonPathAI/1.0"
        }
        
        try:
            response = httpx.get(self.base_url, params=params, headers=headers, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            if data:
                return {
                    "name": search_name,
                    "latitude": float(data[0]["lat"]),
                    "longitude": float(data[0]["lon"]),
                    "suggested": suggested,
                    "original_input": name
                }
        except Exception:
            pass
            
        return {
            "name": search_name,
            "latitude": None,
            "longitude": None,
            "suggested": suggested,
            "original_input": name
        }
