from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os
import uuid
from datetime import datetime
from openai import OpenAI

from delivery_tool import check_delivery_address
from time_tool import normalize_schedule_time
from calculator_tool import calculate_order_total
from food_menu import get_menu, get_menu_formatted, get_restaurant_info

# ───────────────────────────────────────────────
# FastAPI App
# ───────────────────────────────────────────────
app = FastAPI(title="Hottle Restaurant Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ───────────────────────────────────────────────
# OpenAI Client & Data
# ───────────────────────────────────────────────
client = OpenAI()
restaurant = get_restaurant_info()
menu_text = get_menu_formatted()
menu_data = get_menu()

# ───────────────────────────────────────────────
# Tool Definitions (same as main.py)
# ───────────────────────────────────────────────
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_menu",
            "description": "Get the full restaurant menu with categories, items, available sizes, and prices.",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_order_total",
            "description": "Calculate the total price for a customer's order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "description": "List of order items",
                        "items": {
                            "type": "object",
                            "properties": {
                                "item": {"type": "string", "description": "Menu item name"},
                                "size": {"type": "string", "description": "Size/portion"},
                                "quantity": {"type": "integer", "description": "Quantity"}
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
            "description": "Validate a customer's delivery address, correct spelling, check distance.",
            "parameters": {
                "type": "object",
                "properties": {
                    "address": {"type": "string", "description": "Customer delivery address"}
                },
                "required": ["address"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "normalize_schedule_time",
            "description": "Convert natural language time to ISO 8601 datetime.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_text": {"type": "string", "description": "Time expression from customer"}
                },
                "required": ["user_text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_order",
            "description": "Save the finalized order after customer confirms all details.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_data": {
                        "type": "object",
                        "description": "Complete order data",
                        "properties": {
                            "customer_name": {"type": "string"},
                            "phone_number": {"type": "string"},
                            "order_type": {"type": "string", "enum": ["delivery", "pickup", "reservation"]},
                            "items": {
                                "type": "array",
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
                            "total_price": {"type": "number"},
                            "delivery_address": {"type": "string"},
                            "scheduled_time": {"type": "string"},
                            "number_of_guests": {"type": "integer"},
                            "reservation_duration": {"type": "string"},
                            "special_requests": {"type": "string"}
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
1. ALWAYS use tools - never guess prices, times, or addresses
2. Be conversational and friendly
3. If a time is in the past, inform the customer and ask for a new time
4. If delivery address is out of range, politely suggest pickup
5. Validate all information before finalizing
6. For reservations, always ask about number of guests and duration
7. After saving the order, provide the order ID to the customer
8. Handle one step at a time
"""

# ───────────────────────────────────────────────
# Session Storage (in-memory)
# ───────────────────────────────────────────────
sessions: dict[str, dict] = {}


def get_session(session_id: str) -> dict:
    """Get or create a session."""
    if session_id not in sessions:
        sessions[session_id] = {
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}],
            "last_checked_address": None,
            "confirmed_order": None
        }
    return sessions[session_id]


# ───────────────────────────────────────────────
# Tool Execution
# ───────────────────────────────────────────────
def save_order(order_data: dict) -> dict:
    """Save finalized order to JSON file."""
    orders_file = "orders.json"
    if os.path.exists(orders_file):
        with open(orders_file, "r") as f:
            try:
                orders = json.load(f)
            except json.JSONDecodeError:
                orders = []
    else:
        orders = []

    order_data["order_id"] = f"ORD-{len(orders) + 1:04d}"
    order_data["created_at"] = datetime.now().isoformat()
    order_data["status"] = "confirmed"
    orders.append(order_data)

    with open(orders_file, "w") as f:
        json.dump(orders, f, indent=2)

    return {
        "success": True,
        "order_id": order_data["order_id"],
        "message": f"Order {order_data['order_id']} saved successfully!",
        "order": order_data
    }


def execute_tool(tool_name: str, tool_args: dict, session: dict) -> dict:
    """Route tool calls to functions."""
    if tool_name == "get_menu":
        return {"menu": menu_data, "restaurant_info": restaurant}
    elif tool_name == "calculate_order_total":
        return calculate_order_total(tool_args["items"])
    elif tool_name == "check_delivery_address":
        address = tool_args["address"]
        if address == session["last_checked_address"]:
            return {"success": False, "message": "This address was already checked."}
        session["last_checked_address"] = address
        return check_delivery_address(address)
    elif tool_name == "normalize_schedule_time":
        return normalize_schedule_time(tool_args["user_text"])
    elif tool_name == "save_order":
        result = save_order(tool_args["order_data"])
        if result["success"]:
            session["confirmed_order"] = result["order"]
        return result
    return {"error": f"Unknown tool: {tool_name}"}


# ───────────────────────────────────────────────
# Process LLM Response (recursive for tool calls)
# ───────────────────────────────────────────────
def process_response(response, session: dict) -> str:
    """Process model response, handle tool calls recursively."""
    choice = response.choices[0]

    if choice.finish_reason == "tool_calls":
        session["messages"].append(choice.message)

        for tool_call in choice.message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)
            tool_result = execute_tool(tool_name, tool_args, session)

            session["messages"].append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result, default=str)
            })

        next_response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=session["messages"],
            tools=tools,
            tool_choice="auto"
        )
        return process_response(next_response, session)
    else:
        assistant_message = choice.message.content
        session["messages"].append({"role": "assistant", "content": assistant_message})
        return assistant_message


# ───────────────────────────────────────────────
# API Models
# ───────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    confirmed_order: dict | None = None


# ───────────────────────────────────────────────
# API Routes
# ───────────────────────────────────────────────
@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Send a message to the agent and get a reply."""
    session_id = req.session_id or str(uuid.uuid4())
    session = get_session(session_id)

    session["messages"].append({"role": "user", "content": req.message})

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=session["messages"],
        tools=tools,
        tool_choice="auto"
    )

    reply = process_response(response, session)

    return ChatResponse(
        reply=reply,
        session_id=session_id,
        confirmed_order=session.get("confirmed_order")
    )


@app.post("/api/start")
def start_chat():
    """Start a new chat session and get the greeting."""
    session_id = str(uuid.uuid4())
    session = get_session(session_id)

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=session["messages"],
        tools=tools,
        tool_choice="auto"
    )

    greeting = process_response(response, session)

    return {"reply": greeting, "session_id": session_id}


@app.get("/api/menu")
def get_menu_endpoint():
    """Get the restaurant menu."""
    return {"menu": menu_data, "restaurant": restaurant}


@app.get("/api/orders")
def get_orders():
    """Get all saved orders."""
    orders_file = "orders.json"
    if os.path.exists(orders_file):
        with open(orders_file, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []


@app.post("/api/reset")
def reset_session(session_id: str):
    """Reset a chat session."""
    if session_id in sessions:
        del sessions[session_id]
    return {"message": "Session reset"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
