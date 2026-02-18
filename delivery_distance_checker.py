import os
import requests
import urllib.parse
from dotenv import load_dotenv

load_dotenv()

class DeliveryDistanceChecker:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_MAP_API")
        self.threshold_km = float(os.getenv("DELIVERY_THRESHOLD", 5))
        self.restaurant_address = os.getenv("RESTAURANT_ADDRESS")
        self.country = os.getenv("COUNTRY", "canada")

        if not self.api_key or not self.restaurant_address:
            raise ValueError("Missing required environment variables")

    # 1️⃣ Fix spelling & standardize address
    def _geocode_address(self, address):
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            "address": address,
            "components": f"country:{self.country}",
            "key": self.api_key
        }

        r = requests.get(url, params=params)
        data = r.json()

        if data["status"] != "OK":
            return None

        result = data["results"][0]
        return {
            "formatted_address": result["formatted_address"],
            "place_id": result["place_id"]
        }

    # 2️⃣ Calculate driving distance
    def _calculate_distance_km(self, origin, destination):
        url = "https://maps.googleapis.com/maps/api/distancematrix/json"
        params = {
            "origins": origin,
            "destinations": destination,
            "mode": "driving",
            "key": self.api_key
        }

        r = requests.get(url, params=params)
        data = r.json()

        if data["status"] != "OK":
            return None

        element = data["rows"][0]["elements"][0]
        if element["status"] != "OK":
            return None

        return element["distance"]["value"] / 1000  # meters → km

    # 3️⃣ Google Maps reference link
    def _google_maps_link(self, place_id):
        return f"https://www.google.com/maps/place/?q=place_id:{place_id}"

    # 🚀 MAIN METHOD
    def check_delivery(self, customer_address):
        corrected = self._geocode_address(customer_address)

        if not corrected:
            return {
                "success": False,
                "message": "Invalid address"
            }

        distance_km = self._calculate_distance_km(
            self.restaurant_address,
            corrected["formatted_address"]
        )

        if distance_km is None:
            return {
                "success": False,
                "message": "Unable to calculate distance"
            }

        within_delivery = distance_km <= self.threshold_km

        return {
            "success": True,
            "input_address": customer_address,
            "corrected_address": corrected["formatted_address"],
            "distance_km": round(distance_km, 2),
            "delivery_allowed": within_delivery,
            "message": (
                "Within delivery range"
                if within_delivery
                else "Out of delivery border"
            ),
            "google_maps_link": self._google_maps_link(corrected["place_id"])
        }

# checker = DeliveryDistanceChecker()

# result = checker.check_delivery(
#     "10 Downin St, Tornto"
# )

# print(result)
