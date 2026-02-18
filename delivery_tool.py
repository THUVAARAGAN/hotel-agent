
from delivery_distance_checker import DeliveryDistanceChecker


checker = DeliveryDistanceChecker()

def check_delivery_address(address: str) -> dict:
    return checker.check_delivery(address)
