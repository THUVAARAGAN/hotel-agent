import requests
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_MAP_API")

def distance_between_addresses(origin, destination, mode="driving"):
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"

    params = {
        "origins": origin,
        "destinations": destination,
        "mode": mode,  # driving | walking | bicycling | transit
        "key": GOOGLE_API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    if data["status"] != "OK":
        return {"success": False, "message": data["status"]}

    element = data["rows"][0]["elements"][0]

    if element["status"] != "OK":
        return {"success": False, "message": element["status"]}

    return {
        "success": True,
        "distance_text": element["distance"]["text"],
        "distance_meters": element["distance"]["value"],
        "duration_text": element["duration"]["text"],
        "duration_seconds": element["duration"]["value"]
    }

address_1 = "karainagar, Jaffna, Sri Lanka"
address_2 = "Nallur, Jaffna, Sri Lanka"

result = distance_between_addresses(address_1, address_2)

print(result)
