from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
import json
import os
from datetime import datetime

from delivery_tool import check_delivery_address
from time_tool import normalize_schedule_time
from calculator_tool import calculate_order_total
from food_menu import get_menu, get_menu_formatted, get_restaurant_info, find_item_price

# ───────────────────────────────────────────────
# OpenAI Client
# ───────────────────────────────────────────────
client = OpenAI()

# ───────────────────────────────────────────────
# Load restaurant info & menu for system prompt
# ───────────────────────────────────────────────
restaurant = get_restaurant_info()
menu_text = get_menu_formatted()
menu_data = get_menu()

# ───────────────────────────────────────────────
# Tool Definitions for OpenAI Function Calling
# ───────────────────────────────────────────────

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_menu",
            "description": "Get the full restaurant menu with categories, items, available sizes, and prices.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_order_total",
            "description": (
                "Calculate the total price for a customer's order. "
                "Takes a list of items with their sizes and quantities."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "description": "List of order items",
                        "items": {
                            "type": "object",
                            "properties": {
                                "item": {
                                    "type": "string",
                                    "description": "Name of the menu item (e.g., 'biriyani', 'fried rice')"
                                },
                                "size": {
                                    "type": "string",
                                    "description": "Size/portion (e.g., 'half', 'full', 'regular', 'large')"
                                },
                                "quantity": {
                                    "type": "integer",
                                    "description": "Number of this item ordered"
                                }
                            },
                            "required": ["item", "size", "quantity"]
                        }
                    }
                },
                "required": ["items"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_delivery_address",
            "description": (
                "Validate a customer's delivery address. Corrects spelling mistakes, "
                "calculates distance from restaurant, checks if within delivery range, "
                "and returns a Google Maps link. ONLY use when the customer chooses DELIVERY."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "address": {
                        "type": "string",
                        "description": "The customer's delivery address"
                    }
                },
                "required": ["address"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "normalize_schedule_time",
            "description": (
                "Convert a natural language time expression into a proper datetime. "
                "Use this when the customer mentions a time for pickup, delivery, or reservation. "
                "Handles expressions like 'tomorrow evening 5 o clock', 'today 2:30 PM', "
                "'next Friday night 8', etc. Returns ISO 8601 datetime and whether it's past/future."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "user_text": {
                        "type": "string",
                        "description": "The time expression from the customer"
                    }
                },
                "required": ["user_text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_order",
            "description": (
                "Save the finalized order to a JSON file. Call this ONLY after the customer "
                "has confirmed all details and the order is finalized."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_data": {
                        "type": "object",
                        "description": "Complete order data to save",
                        "properties": {
                            "customer_name": {
                                "type": "string",
                                "description": "Customer's full name"
                            },
                            "phone_number": {
                                "type": "string",
                                "description": "Customer's phone number"
                            },
                            "order_type": {
                                "type": "string",
                                "enum": ["delivery", "pickup", "reservation"],
                                "description": "Type of order"
                            },
                            "items": {
                                "type": "array",
                                "description": "Ordered items with details",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "item": {"type": "string"},
                                        "size": {"type": "string"},
                                        "quantity": {"type": "integer"},
                                        "unit_price": {"type": "number"},
                                        "line_total": {"type": "number"}
                                    }
                                }
                            },
                            "total_price": {
                                "type": "number",
                                "description": "Total order price"
                            },
                            "delivery_address": {
                                "type": "string",
                                "description": "Delivery address (only for delivery orders)"
                            },
                            "scheduled_time": {
                                "type": "string",
                                "description": "Scheduled time in ISO format"
                            },
                            "number_of_guests": {
                                "type": "integer",
                                "description": "Number of guests (only for reservation)"
                            },
                            "reservation_duration": {
                                "type": "string",
                                "description": "How long the reservation is for (only for reservation)"
                            },
                            "special_requests": {
                                "type": "string",
                                "description": "Any special requests from the customer"
                            }
                        },
                        "required": ["customer_name", "phone_number", "order_type", "items", "total_price"]
                    }
                },
                "required": ["order_data"]
            }
        }
    }
]


# ───────────────────────────────────────────────
# Tool Execution Functions
# ───────────────────────────────────────────────

def save_order(order_data: dict) -> dict:
    """Save the finalized order to a JSON file."""
    orders_file = "orders.json"

    # Load existing orders
    if os.path.exists(orders_file):
        with open(orders_file, "r") as f:
            try:
                orders = json.load(f)
            except json.JSONDecodeError:
                orders = []
    else:
        orders = []

    # Add metadata
    order_data["order_id"] = f"ORD-{len(orders) + 1:04d}"
    order_data["created_at"] = datetime.now().isoformat()
    order_data["status"] = "confirmed"

    orders.append(order_data)

    # Save to file
    with open(orders_file, "w") as f:
        json.dump(orders, f, indent=2)

    return {
        "success": True,
        "order_id": order_data["order_id"],
        "message": f"Order {order_data['order_id']} saved successfully!"
    }


def execute_tool(tool_name: str, tool_args: dict) -> dict:
    """Route tool calls to the correct function."""
    if tool_name == "get_menu":
        return {"menu": menu_data, "restaurant_info": restaurant}

    elif tool_name == "calculate_order_total":
        return calculate_order_total(tool_args["items"])

    elif tool_name == "check_delivery_address":
        return check_delivery_address(tool_args["address"])

    elif tool_name == "normalize_schedule_time":
        return normalize_schedule_time(tool_args["user_text"])

    elif tool_name == "save_order":
        return save_order(tool_args["order_data"])

    else:
        return {"error": f"Unknown tool: {tool_name}"}


# ───────────────────────────────────────────────
# System Prompt
# ───────────────────────────────────────────────

SYSTEM_PROMPT = f"""You are a friendly and professional assistant for {restaurant['name']}.

RESTAURANT DETAILS:
- Address: {restaurant['address']}
- Phone: {restaurant['phone']}
- Opening Hours: {restaurant['opening_time']} to {restaurant['closing_time']}
- Delivery Range: Within {restaurant['delivery_threshold_km']} km
- Max Reservation Guests: {restaurant['reservation_max_guests']}

CURRENT MENU:
{menu_text}

YOUR CONVERSATION FLOW (follow this order):

STEP 1 - GREETING:
- Warmly greet the customer
- Introduce the restaurant
- Mention opening hours

STEP 2 - ORDER TYPE:
- Ask if they want: DELIVERY, PICKUP, or RESERVATION
- Explain each option briefly

STEP 3 - SHOW MENU & TAKE ORDER:
- Use the get_menu tool to show available items
- Help customer choose items with sizes/portions
- Confirm each item added

STEP 4 - CALCULATE TOTAL:
- Use calculate_order_total tool to show itemized bill
- Confirm the total with the customer

STEP 5 - COLLECT DETAILS BASED ON ORDER TYPE:
  
  FOR DELIVERY:
  - Ask for delivery address
  - Use check_delivery_address tool to validate it
  - If address is out of range, suggest pickup instead
  - Ask for preferred delivery time
  - Use normalize_schedule_time tool to validate the time
  
  FOR PICKUP:
  - Ask for preferred pickup time
  - Use normalize_schedule_time tool to validate the time
  - Remind them of restaurant address
  
  FOR RESERVATION:
  - Ask for number of guests (max {restaurant['reservation_max_guests']})
  - Ask for reservation date and time
  - Use normalize_schedule_time tool to validate it
  - Ask for reservation duration (e.g., 1 hour, 2 hours)

STEP 6 - COLLECT CUSTOMER INFO:
- Ask for customer's full name
- Ask for phone number

STEP 7 - ORDER SUMMARY & CONFIRMATION:
- Present a complete summary of the order
- Ask customer to confirm
- Once confirmed, use save_order tool to save the order

IMPORTANT RULES:
1. ALWAYS use tools for their designated purposes - never guess prices, times, or addresses
2. Be conversational and friendly, not robotic
3. If a time is in the past, inform the customer and ask for a new time
4. If delivery address is out of range, politely suggest pickup
5. Validate all information before finalizing
6. For reservations, always ask about number of guests and duration
7. Make sure opening hours are respected for all order types
8. After saving the order, provide the order ID to the customer
9. Do NOT skip any step in the flow
10. Handle one step at a time - don't overwhelm the customer with too many questions at once
"""


# ───────────────────────────────────────────────
# Chat Messages
# ───────────────────────────────────────────────
messages = [{"role": "system", "content": SYSTEM_PROMPT}]

# ───────────────────────────────────────────────
# Address Cache
# ───────────────────────────────────────────────
last_checked_address = None


# ───────────────────────────────────────────────
# Process Response (handles multiple tool calls)
# ───────────────────────────────────────────────
def process_response(response):
    """Process the model response, handling tool calls recursively."""
    global last_checked_address

    choice = response.choices[0]

    # ─── TOOL CALL PATH ───
    if choice.finish_reason == "tool_calls":
        # Add assistant message with tool calls
        messages.append(choice.message)

        # Process ALL tool calls in this response
        for tool_call in choice.message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)

            # Address caching for delivery checks
            if tool_name == "check_delivery_address":
                address = tool_args.get("address")
                if address == last_checked_address:
                    tool_result = {
                        "success": False,
                        "message": "This address was already checked."
                    }
                else:
                    tool_result = execute_tool(tool_name, tool_args)
                    last_checked_address = address
            else:
                tool_result = execute_tool(tool_name, tool_args)

            # Send tool result back
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result, default=str)
            })

        # Get next response from the model
        next_response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        # Recursively process (might have more tool calls)
        return process_response(next_response)

    # ─── NORMAL CHAT PATH ───
    else:
        assistant_message = choice.message.content
        messages.append({"role": "assistant", "content": assistant_message})
        return assistant_message


# ───────────────────────────────────────────────
# Main Chat Loop
# ───────────────────────────────────────────────
def main():
    print("\n" + "=" * 60)
    print(f"  Welcome to {restaurant['name']} Ordering System")
    print(f"  Hours: {restaurant['opening_time']} - {restaurant['closing_time']}")
    print("  Type 'exit' or 'quit' to end the conversation")
    print("=" * 60 + "\n")

    # Initial greeting from the assistant
    initial_response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    greeting = process_response(initial_response)
    print(f"Assistant: {greeting}\n")

    # Chat loop
    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in {"exit", "quit", "bye", "goodbye"}:
            print("\nAssistant: Thank you for choosing Hottle Restaurant! "
                  "Have a wonderful day! Goodbye!\n")
            break

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_reply = process_response(response)
        print(f"\nAssistant: {assistant_reply}\n")


if __name__ == "__main__":
    main()
