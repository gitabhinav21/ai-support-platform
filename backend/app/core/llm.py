from langchain_groq import ChatGroq
from groq import Groq
from pydantic import SecretStr
from app.core.config import settings


def get_groq_client() -> Groq:
    """Raw Groq client for direct API calls"""
    return Groq(api_key=settings.groq_api_key)


def get_llm(temperature: float = 0.7) -> ChatGroq:
    """LangChain Groq LLM for agents — creative responses"""
    return ChatGroq(
        api_key=SecretStr(settings.groq_api_key or ""),
        model=settings.groq_model,
        temperature=temperature
    )


def get_fast_llm() -> ChatGroq:
    """Faster smaller model for intent detection only"""
    return ChatGroq(
        api_key=SecretStr(settings.groq_api_key or ""),
        model="openai/gpt-oss-120b",
        temperature=0.0
    )