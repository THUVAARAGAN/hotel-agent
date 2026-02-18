import requests
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_MAP_API")

def correct_address(address, country=None):
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    
    params = {
        "address": address,
        "key": GOOGLE_API_KEY
    }

    # Optional: restrict to country for better accuracy
    if country:
        params["components"] = f"country:{country}"

    response = requests.get(url, params=params)
    data = response.json()

    if data["status"] != "OK":
        return {
            "success": False,
            "message": data["status"],
            "corrected_address": None
        }

    result = data["results"][0]

    return {
        "success": True,
        "corrected_address": result["formatted_address"],
        "latitude": result["geometry"]["location"]["lat"],
        "longitude": result["geometry"]["location"]["lng"],
        "place_id": result["place_id"]
    }

address = "nalur, jafna"
result = correct_address(address, country="sri lanka")

print(result)
