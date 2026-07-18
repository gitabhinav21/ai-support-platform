from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from app.core.llm import get_llm
from app.core.database import SessionLocal
from app.models.models import Order
import random


def get_order_from_db(order_number: str) -> dict | None:
    """Fetch order from database by order number"""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(
            Order.order_number == order_number
        ).first()

        if order:
            return {
                "order_number": order.order_number,
                "product_name": str(order.product_name),
                "status": str(order.status.value),
                "tracking_number": str(order.tracking_number or "Not assigned yet"),
                "total_amount": order.total_amount,
                "created_at": str(order.created_at)
            }
        return None
    finally:
        db.close()


def generate_mock_order(order_number: str) -> dict:
    """
    Generate a mock order for demo purposes
    Used when order not found in database
    """
    statuses = ["processing", "shipped", "out for delivery", "delivered"]
    return {
        "order_number": order_number,
        "product_name": "Sample Product",
        "status": random.choice(statuses),
        "tracking_number": f"TRK{random.randint(100000, 999999)}",
        "estimated_delivery": "2-3 business days",
        "last_update": "Package is on the way"
    }


ORDER_SYSTEM_PROMPT = """You are an order tracking assistant for an e-commerce company.
You help customers track their orders and understand order status.

When given order information, explain it clearly and helpfully.
If order is delayed, apologize and provide helpful next steps.
Always be empathetic and professional."""


def run_order_agent(message: str, conversation_history: list = []) -> dict:
    """
    Order Agent — tracks orders and provides status updates

    Args:
        message: customer message
        conversation_history: previous messages

    Returns:
        dict with response and metadata
    """
    llm = get_llm(temperature=0.3)

    # Try to extract order number from message
    words = message.upper().split()
    order_number = None
    for word in words:
        if word.startswith("ORD") or word.startswith("ORDER"):
            order_number = word
            break

    # Get order info
    order_info = None
    if order_number:
        order_info = get_order_from_db(order_number)

    if not order_info and order_number:
        order_info = generate_mock_order(order_number)

    # Build context for AI
    order_context = ""
    if order_info:
        order_context = f"\nOrder Information:\n{order_info}"
    else:
        order_context = "\nNo specific order number found in message."

    messages: list[BaseMessage] = [
        SystemMessage(content=ORDER_SYSTEM_PROMPT + order_context)
    ]

    for msg in conversation_history[-4:]:
        messages.append(HumanMessage(content=msg))

    messages.append(HumanMessage(content=message))

    response = llm.invoke(messages)

    content = response.content
    if isinstance(content, list):
        content = content[0] if content else ""

    return {
        "agent": "order",
        "response": str(content),
        "order_info": order_info,
        "confidence": "high"
    }