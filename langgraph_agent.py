from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from datetime import datetime

from calculator_tool import calculate_order_total
from time_tool import normalize_schedule_time
from food_menu import get_menu_formatted, get_restaurant_info


# ─── Tool Definitions ───────────────────────────────────────

@tool
def calculator(items: list[dict]) -> dict:
    """Calculate the total price for a customer's order.

    Args:
        items: List of order items. Each item must have:
            - item (str): Menu item name (e.g., 'biriyani', 'fried rice')
            - size (str): Size/portion (e.g., 'half', 'full', 'regular')
            - quantity (int): Number of items

    Example input: [{"item": "biriyani", "size": "full", "quantity": 2}]

    Returns itemized breakdown with total price.
    """
    return calculate_order_total(items)


@tool
def get_current_time() -> str:
    """Get the current date and time. Use this when you need to know what time or day it is."""
    now = datetime.now()
    return now.strftime("%A, %B %d, %Y at %I:%M %p")


@tool
def time_normalizer(user_text: str) -> dict:
    """Convert a natural language time expression into a proper ISO 8601 datetime.

    Use this when a user mentions a time like 'tomorrow evening 5', 'today 2:30 PM',
    'next Friday night 8', etc.

    Args:
        user_text: The time expression from the user (e.g., 'tomorrow 5 PM')

    Returns normalized datetime, status (past/future), and suggestion if past.
    """
    return normalize_schedule_time(user_text)


# ─── Agent Setup ─────────────────────────────────────────────

restaurant = get_restaurant_info()
menu_text = get_menu_formatted()

SYSTEM_PROMPT = f"""You are a friendly and helpful assistant for {restaurant['name']}.

RESTAURANT INFO:
- Address: {restaurant['address']}
- Phone: {restaurant['phone']}
- Hours: {restaurant['opening_time']} to {restaurant['closing_time']}

MENU:
{menu_text}

You have access to these tools:
1. **calculator** - Calculate order totals. Pass a list of items with name, size, and quantity.
2. **get_current_time** - Get the current date and time.
3. **time_normalizer** - Parse natural language time expressions into proper datetimes.

RULES:
- Always use the calculator tool when the user asks to calculate an order total.
- Always use the time_normalizer tool when the user provides a time expression.
- Use get_current_time when you need to know the current time.
- Be conversational, friendly, and helpful.
- Never guess prices — always use the calculator tool.
"""

tools = [calculator, get_current_time, time_normalizer]

llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0)

memory = MemorySaver()

agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT, checkpointer=memory)


# ─── CLI Chat Loop ───────────────────────────────────────────

def main():
    print("\n" + "=" * 60)
    print(f"  {restaurant['name']} - LangGraph Agent")
    print("  Tools: Calculator | Time Normalizer | Current Time")
    print("  Type 'exit' or 'quit' to end")
    print("=" * 60 + "\n")

    config = {"configurable": {"thread_id": "session-1"}}

    result = agent.invoke(
        {"messages": [("user", "Hello!")]},
        config=config,
    )
    print(f"Assistant: {result['messages'][-1].content}\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in {"exit", "quit", "bye", "goodbye"}:
            print(f"\nAssistant: Thank you for visiting {restaurant['name']}! Goodbye!\n")
            break

        result = agent.invoke(
            {"messages": [("user", user_input)]},
            config=config,
        )
        print(f"\nAssistant: {result['messages'][-1].content}\n")


if __name__ == "__main__":
    main()
