from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from app.core.llm import get_llm
from app.core.database import SessionLocal
from app.models.models import Ticket, TicketStatus, TicketPriority
import uuid


def create_ticket_in_db(
    user_id: str,
    title: str,
    description: str,
    priority: TicketPriority = TicketPriority.medium
) -> dict:
    """Creates a support ticket in the database"""
    db = SessionLocal()
    try:
        ticket_number = f"TKT{str(uuid.uuid4())[:8].upper()}"

        ticket = Ticket(
            id=str(uuid.uuid4()),
            ticket_number=ticket_number,
            user_id=user_id,
            title=title,
            description=description,
            status=TicketStatus.open,
            priority=priority
        )

        db.add(ticket)
        db.commit()
        db.refresh(ticket)

        return {
            "success": True,
            "ticket_number": ticket_number,
            "status": "open",
            "priority": priority.value
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": str(e)
        }
    finally:
        db.close()


def detect_priority(message: str) -> TicketPriority:
    """Detects ticket priority from message content"""
    message_lower = message.lower()

    urgent_keywords = ["urgent", "immediately", "asap", "emergency", "critical"]
    high_keywords = ["important", "serious", "broken", "not working", "damaged"]

    if any(kw in message_lower for kw in urgent_keywords):
        return TicketPriority.urgent
    elif any(kw in message_lower for kw in high_keywords):
        return TicketPriority.high
    return TicketPriority.medium


TICKET_SYSTEM_PROMPT = """You are a support ticket specialist.
When a customer has a complex issue that needs human attention:
1. Acknowledge their problem empathetically
2. Tell them a ticket has been created
3. Provide the ticket number
4. Set expectations for response time (24-48 hours)
5. Ask if they need anything else

Always be professional and reassuring."""


def run_ticket_agent(
    message: str,
    user_id: str = "anonymous",
    conversation_history: list = []
) -> dict:
    """
    Ticket Agent — creates support tickets for complex issues

    Args:
        message: customer message
        user_id: ID of the customer
        conversation_history: previous messages

    Returns:
        dict with response and ticket details
    """
    llm = get_llm(temperature=0.3)

    # Detect priority
    priority = detect_priority(message)

    # Create ticket in database
    ticket_result = create_ticket_in_db(
        user_id=user_id,
        title=message[:100],  # first 100 chars as title
        description=message,
        priority=priority
    )

    # Build context for AI
    ticket_context = ""
    if ticket_result["success"]:
        ticket_context = f"""
Ticket Created Successfully:
- Ticket Number: {ticket_result['ticket_number']}
- Priority: {ticket_result['priority']}
- Status: Open
- Expected response: 24-48 hours"""

    messages: list[BaseMessage] = [
        SystemMessage(content=TICKET_SYSTEM_PROMPT + ticket_context)
    ]

    for msg in conversation_history[-4:]:
        messages.append(HumanMessage(content=msg))

    messages.append(HumanMessage(content=message))

    response = llm.invoke(messages)

    content = response.content
    if isinstance(content, list):
        content = content[0] if content else ""

    return {
        "agent": "ticket",
        "response": str(content),
        "ticket": ticket_result,
        "confidence": "high"
    }