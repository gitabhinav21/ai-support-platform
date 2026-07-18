from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from app.core.llm import get_fast_llm, get_llm
from app.agents.faq_agent import run_faq_agent
from app.agents.order_agent import run_order_agent
from app.agents.refund_agent import run_refund_agent
from app.agents.ticket_agent import run_ticket_agent
from enum import Enum
from app.core.sentiment import analyze_sentiment, should_escalate, get_sentiment_emoji


class AgentType(str, Enum):
    FAQ = "faq"
    ORDER = "order"
    REFUND = "refund"
    TICKET = "ticket"
    GENERAL = "general"


INTENT_SYSTEM_PROMPT = """You are an intent classifier for a customer support system.
Classify the customer message into exactly one of these categories:

- faq: General questions about policies, products, shipping, returns
- order: Questions about order status, tracking, delivery
- refund: Requests for refunds, returns, damaged products
- ticket: Complex issues needing human support, complaints, account issues
- general: Greetings, thank you, anything else

Reply with ONLY the category word. Nothing else."""


GENERAL_SYSTEM_PROMPT = """You are a friendly customer support assistant.
Handle greetings, thank you messages, and general conversation warmly.
Keep responses brief and helpful.
Always offer to help with orders, refunds, or any questions."""


def classify_intent(message: str) -> AgentType:
    """Classifies customer message intent"""
    llm = get_fast_llm()

    response = llm.invoke([
        SystemMessage(content=INTENT_SYSTEM_PROMPT),
        HumanMessage(content=message)
    ])

    content = response.content
    if isinstance(content, list):
        content = content[0] if content else "general"

    intent = str(content).strip().lower()

    intent_map = {
        "faq": AgentType.FAQ,
        "order": AgentType.ORDER,
        "refund": AgentType.REFUND,
        "ticket": AgentType.TICKET,
        "general": AgentType.GENERAL
    }

    return intent_map.get(intent, AgentType.GENERAL)


def run_general_agent(message: str) -> dict:
    """Handles general conversation"""
    llm = get_llm(temperature=0.7)

    messages: list[BaseMessage] = [
        SystemMessage(content=GENERAL_SYSTEM_PROMPT),
        HumanMessage(content=message)
    ]

    response = llm.invoke(messages)
    content = response.content
    if isinstance(content, list):
        content = content[0] if content else ""

    return {
        "agent": "general",
        "response": str(content),
        "confidence": "high"
    }


def process_message(
    message: str,
    user_id: str = "anonymous",
    conversation_history: list = []
) -> dict:
    """
    Main orchestrator function
    Takes customer message → detects intent → routes to correct agent → returns response

    Args:
        message: customer message
        user_id: customer ID
        conversation_history: previous messages for context

    Returns:
        dict with agent response and metadata
    """
    # Step 1 — Detect intent
    intent = classify_intent(message)

    # Step 2 — Route to correct agent
    if intent == AgentType.FAQ:
        result = run_faq_agent(message, conversation_history)

    elif intent == AgentType.ORDER:
        result = run_order_agent(message, conversation_history)

    elif intent == AgentType.REFUND:
        result = run_refund_agent(message, conversation_history)

    elif intent == AgentType.TICKET:
        result = run_ticket_agent(message, user_id, conversation_history)

    else:
        result = run_general_agent(message)

    # Step 3 — Add intent to result
    result["intent"] = intent.value

    # Step 4 — Analyze sentiment
    sentiment = analyze_sentiment(message)
    result["sentiment"] = sentiment
    result["sentiment_emoji"] = get_sentiment_emoji(sentiment)
    result["should_escalate"] = should_escalate(sentiment)

    # Step 5 — Auto escalate if needed
    if should_escalate(sentiment) and intent != AgentType.TICKET:
        result["escalation_note"] = "Customer seems upset — consider human escalation"

    return result