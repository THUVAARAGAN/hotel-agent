from food_menu import MENU


def calculate_order_total(items: list) -> dict:
    """
    Calculate the total price for an order.

    Args:
        items: List of dicts, each with 'item', 'size', and 'quantity'.
               Example: [{"item": "biriyani", "size": "full", "quantity": 2}]

    Returns:
        dict with itemized breakdown and total price.
    """
    breakdown = []
    total = 0.0
    errors = []

    for entry in items:
        item_name = entry.get("item", "").lower().strip()
        size = entry.get("size", "").lower().strip()
        quantity = entry.get("quantity", 1)

        found = False
        for category, menu_items in MENU.items():
            if item_name in menu_items:
                sizes = menu_items[item_name]
                if size in sizes:
                    price = sizes[size]
                    line_total = price * quantity
                    total += line_total
                    breakdown.append({
                        "item": item_name.title(),
                        "size": size,
                        "quantity": quantity,
                        "unit_price": price,
                        "line_total": round(line_total, 2)
                    })
                    found = True
                else:
                    available = list(sizes.keys())
                    errors.append(
                        f"Size '{size}' not available for '{item_name}'. "
                        f"Available: {', '.join(available)}"
                    )
                    found = True
                break

        if not found:
            errors.append(f"Item '{item_name}' not found in menu.")

    result = {
        "success": len(errors) == 0,
        "breakdown": breakdown,
        "total": round(total, 2),
    }

    if errors:
        result["errors"] = errors

    return result
