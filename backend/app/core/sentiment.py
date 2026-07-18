from app.core.llm import get_fast_llm
from langchain_core.messages import HumanMessage, SystemMessage

SENTIMENT_PROMPT = """Analyze the sentiment of this customer message.
Reply with exactly one word:
- positive (happy, satisfied, grateful)
- negative (angry, frustrated, upset, complaining)
- urgent (emergency, account hacked, immediate help needed)
- neutral (normal question, general inquiry)

Reply with ONLY one word."""


def analyze_sentiment(message: str) -> str:
    """
    Analyzes sentiment of customer message
    Returns: positive, negative, urgent, or neutral
    """
    try:
        llm = get_fast_llm()
        response = llm.invoke([
            SystemMessage(content=SENTIMENT_PROMPT),
            HumanMessage(content=message)
        ])
        content = response.content
        if isinstance(content, list):
            content = content[0] if content else "neutral"
        
        sentiment = str(content).strip().lower()
        valid = ["positive", "negative", "urgent", "neutral"]
        return sentiment if sentiment in valid else "neutral"
    except:
        return "neutral"


def should_escalate(sentiment: str) -> bool:
    """Returns True if customer should be escalated to human agent"""
    return sentiment in ["urgent", "negative"]


def get_sentiment_emoji(sentiment: str) -> str:
    """Returns emoji for sentiment"""
    emojis = {
        "positive": "😊",
        "negative": "😤",
        "urgent": "🚨",
        "neutral": "😐"
    }
    return emojis.get(sentiment, "😐")