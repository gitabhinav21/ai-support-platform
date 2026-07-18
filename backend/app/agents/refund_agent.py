from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from app.core.llm import get_llm
from app.core.database import SessionLocal
from app.models.models import Order, OrderStatus
import uuid
from app.rag.retriever import retrieve_for_refund


def create_refund_request(order_number: str, reason: str) -> dict:
    """Creates a refund request in the database"""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(
            Order.order_number == order_number
        ).first()

        if order:
            setattr(order, 'status', OrderStatus.refunded)
            db.commit()
            return {
                "success": True,
                "refund_id": f"REF{str(uuid.uuid4())[:8].upper()}",
                "order_number": order_number,
                "message": "Refund initiated successfully"
            }
        return {
            "success": False,
            "message": "Order not found"
        }
    finally:
        db.close()


REFUND_SYSTEM_PROMPT = """You are a refund specialist for an e-commerce company.
You help customers with:
- Refund requests for damaged or wrong products
- Return initiation
- Refund status updates
- Refund policy explanation

Refund Policy:
- Full refund within 30 days of delivery
- Damaged products: immediate refund approved
- Wrong item received: full refund + free return shipping
- Change of mind: refund minus 10% restocking fee
- Refund processing time: 5-7 business days

Always be empathetic, especially for damaged product cases.
Collect order number and reason before processing refund."""


def run_refund_agent(message: str, conversation_history: list = []) -> dict:
    """
    Refund Agent — handles refund and return requests

    Args:
        message: customer message
        conversation_history: previous messages

    Returns:
        dict with response and metadata
    """
    llm = get_llm(temperature=0.2)

    # Try to extract order number
    words = message.upper().split()
    order_number = None
    for word in words:
        if word.startswith("ORD") or word.startswith("REF"):
            order_number = word
            break

    # Check if refund should be processed
    refund_keywords = ["refund", "return", "damaged", "broken", "wrong item"]
    should_process = any(kw in message.lower() for kw in refund_keywords)

    refund_result = None
    if order_number and should_process:
        refund_result = create_refund_request(
            order_number,
            reason=message
        )

    # Get relevant refund policy from Qdrant
    policy_context = retrieve_for_refund(message)
    
    refund_context = ""
    if policy_context:
        refund_context += f"\nRelevant Policy:\n{policy_context}"
    if refund_result:
        refund_context += f"\nRefund Status: {refund_result}"

    messages: list[BaseMessage] = [
        SystemMessage(content=REFUND_SYSTEM_PROMPT + refund_context)
    ]

    for msg in conversation_history[-4:]:
        messages.append(HumanMessage(content=msg))

    messages.append(HumanMessage(content=message))

    response = llm.invoke(messages)

    content = response.content
    if isinstance(content, list):
        content = content[0] if content else ""

    return {
        "agent": "refund",
        "response": str(content),
        "refund_result": refund_result,
        "confidence": "high"
    }