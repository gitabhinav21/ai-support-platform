from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from app.core.llm import get_llm
from app.rag.retriever import retrieve_for_faq

FAQ_SYSTEM_PROMPT = """You are a helpful customer support agent for an e-commerce company.
Answer customer questions using the provided context from the knowledge base.
If the context contains relevant information, use it to give accurate answers.
If the context doesn't contain relevant information, use your general knowledge.
Always be polite, concise and helpful.
Never make up information that isn't in the context."""


def run_faq_agent(message: str, conversation_history: list = []) -> dict:
    """
    FAQ Agent — answers questions using RAG
    Searches knowledge base first, then generates answer
    """
    llm = get_llm(temperature=0.3)

    # Step 1 — Retrieve relevant docs from Qdrant
    context = retrieve_for_faq(message)

    # Step 2 — Build prompt with context
    system_prompt = FAQ_SYSTEM_PROMPT
    if context:
        system_prompt += f"\n\nRelevant information from knowledge base:\n{context}"

    messages: list[BaseMessage] = [
        SystemMessage(content=system_prompt)
    ]

    # Add conversation history
    for msg in conversation_history[-4:]:
        messages.append(HumanMessage(content=msg))

    # Add current message
    messages.append(HumanMessage(content=message))

    # Step 3 — Generate response
    response = llm.invoke(messages)

    content = response.content
    if isinstance(content, list):
        content = content[0] if content else ""

    return {
        "agent": "faq",
        "response": str(content),
        "context_used": bool(context),
        "confidence": "high"
    }