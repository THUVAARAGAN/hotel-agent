RESTAURANT_INFO = {
    "name": "Hottle Restaurant",
    "address": "200 Front Street West, Toronto, ON",
    "phone": "+1 416-555-0100",
    "opening_time": "10:00 AM",
    "closing_time": "11:00 PM",
    "timezone": "America/Toronto",
    "delivery_threshold_km": 5,
    "reservation_max_guests": 20
}

MENU = {
    "Starters": {
        "spring rolls": {"small": 5.99, "regular": 8.99},
        "soup of the day": {"regular": 6.99, "large": 9.99},
        "garlic bread": {"regular": 4.99},
        "chicken wings": {"6 pcs": 7.99, "12 pcs": 13.99},
    },
    "Main Course": {
        "biriyani": {"half": 10.99, "full": 16.99},
        "fried rice": {"half": 8.99, "full": 13.99},
        "noodles": {"half": 7.99, "full": 12.99},
        "grilled chicken": {"regular": 14.99, "large": 19.99},
        "butter chicken": {"half": 11.99, "full": 17.99},
        "pasta alfredo": {"regular": 12.99, "large": 16.99},
    },
    "Beverages": {
        "soft drink": {"regular": 2.49, "large": 3.49},
        "fresh juice": {"regular": 4.99, "large": 6.99},
        "tea": {"regular": 2.99},
        "coffee": {"regular": 3.49, "large": 4.49},
    },
    "Desserts": {
        "ice cream": {"single scoop": 3.99, "double scoop": 5.99},
        "chocolate cake": {"slice": 5.99, "whole": 24.99},
        "fruit salad": {"regular": 6.99},
    }
}


def get_menu() -> dict:
    """Return the full menu with categories, items, sizes, and prices."""
    return MENU


def get_restaurant_info() -> dict:
    """Return restaurant information including hours."""
    return RESTAURANT_INFO


def get_menu_formatted() -> str:
    """Return a nicely formatted menu string for display."""
    lines = []
    lines.append(f"{'='*50}")
    lines.append(f"  {RESTAURANT_INFO['name']} - Menu")
    lines.append(f"  Open: {RESTAURANT_INFO['opening_time']} - {RESTAURANT_INFO['closing_time']}")
    lines.append(f"{'='*50}")

    for category, items in MENU.items():
        lines.append(f"\n--- {category} ---")
        for item_name, sizes in items.items():
            size_str = " | ".join([f"{sz}: ${pr:.2f}" for sz, pr in sizes.items()])
            lines.append(f"  {item_name.title()}: {size_str}")

    lines.append(f"\n{'='*50}")
    return "\n".join(lines)


def find_item_price(item_name: str, size: str) -> dict:
    """Find the price of a specific item and size from the menu."""
    item_name = item_name.lower().strip()
    size = size.lower().strip()

    for category, items in MENU.items():
        if item_name in items:
            sizes = items[item_name]
            if size in sizes:
                return {
                    "success": True,
                    "item": item_name,
                    "size": size,
                    "price": sizes[size],
                    "category": category
                }
            else:
                available = list(sizes.keys())
                return {
                    "success": False,
                    "message": f"Size '{size}' not available for {item_name}. Available sizes: {', '.join(available)}"
                }

    return {
        "success": False,
        "message": f"Item '{item_name}' not found in the menu."
    }
