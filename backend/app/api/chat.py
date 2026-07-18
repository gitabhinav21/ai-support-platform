from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from app.agents.orchestrator import process_message
from app.schemas.schemas import MessageCreate
from app.core.database import SessionLocal
from app.models.models import Conversation, Message, MessageRole
import uuid
import json
import asyncio

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/message")
async def send_message(message_data: MessageCreate):
    """Main chat endpoint"""
    db = SessionLocal()
    try:
        conversation_id = message_data.conversation_id
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
            conversation = Conversation(
                id=conversation_id,
                user_id="4aaf8b84-e6c1-42d8-82b5-c489df5ba169",
                title=message_data.content[:50]
            )
            db.add(conversation)
            db.commit()

        # Save user message
        user_message = Message(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role=MessageRole.user,
            content=message_data.content
        )
        db.add(user_message)
        db.commit()

        # Get conversation history
        history = db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at).all()
        history_list = [msg.content for msg in history[-6:]]

        # Process through orchestrator
        result = process_message(
            message=message_data.content,
            user_id="4aaf8b84-e6c1-42d8-82b5-c489df5ba169",
            conversation_history=history_list
        )

        # Save AI response
        ai_message = Message(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role=MessageRole.assistant,
            content=result["response"],
            agent_type=result["agent"],
            sentiment=result.get("sentiment", "neutral")
        )
        db.add(ai_message)
        db.commit()

        return {
            "conversation_id": conversation_id,
            "intent": result["intent"],
            "agent": result["agent"],
            "response": result["response"],
            "sentiment": result.get("sentiment", "neutral"),
            "sentiment_emoji": result.get("sentiment_emoji", "😐"),
            "should_escalate": result.get("should_escalate", False),
            "escalation_note": result.get("escalation_note", ""),
            "message_id": str(ai_message.id)
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.get("/history/{conversation_id}")
async def get_chat_history(conversation_id: str):
    """Get all messages for a conversation"""
    db = SessionLocal()
    try:
        messages = db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at).all()

        return {
            "conversation_id": conversation_id,
            "messages": [
                {
                    "id": str(msg.id),
                    "role": str(msg.role.value),
                    "content": str(msg.content),
                    "agent_type": str(msg.agent_type) if bool(msg.agent_type) else None,
                    "sentiment": str(msg.sentiment) if bool(msg.sentiment) else None,
                    "created_at": str(msg.created_at)
                }
                for msg in messages
            ]
        }
    finally:
        db.close()


@router.websocket("/ws/{conversation_id}")
async def websocket_chat(websocket: WebSocket, conversation_id: str):
    """WebSocket endpoint for real-time streaming"""
    await websocket.accept()
    db = SessionLocal()

    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            user_message_content = message_data.get("content", "")

            # Save user message
            user_msg = Message(
                id=str(uuid.uuid4()),
                conversation_id=conversation_id,
                role=MessageRole.user,
                content=user_message_content
            )
            db.add(user_msg)
            db.commit()

            # Send typing indicator
            await websocket.send_text(json.dumps({
                "type": "typing",
                "content": ""
            }))

            # Get history
            history = db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at).all()
            history_list = [msg.content for msg in history[-6:]]

            # Process through orchestrator
            result = process_message(
                message=user_message_content,
                user_id="4aaf8b84-e6c1-42d8-82b5-c489df5ba169",
                conversation_history=history_list
            )

            # Stream response word by word
            words = result["response"].split(" ")
            full_response = ""

            for i, word in enumerate(words):
                chunk = word + (" " if i < len(words) - 1 else "")
                full_response += chunk
                await websocket.send_text(json.dumps({
                    "type": "chunk",
                    "content": chunk,
                    "agent": result["agent"],
                    "intent": result["intent"]
                }))
                await asyncio.sleep(0.05)

            # Send completion signal
            await websocket.send_text(json.dumps({
                "type": "done",
                "content": full_response,
                "agent": result["agent"],
                "intent": result["intent"],
                "sentiment": result.get("sentiment", "neutral"),
                "sentiment_emoji": result.get("sentiment_emoji", "😐"),
                "should_escalate": result.get("should_escalate", False)
            }))

            # Save AI response
            ai_msg = Message(
                id=str(uuid.uuid4()),
                conversation_id=conversation_id,
                role=MessageRole.assistant,
                content=full_response,
                agent_type=result["agent"],
                sentiment=result.get("sentiment", "neutral")
            )
            db.add(ai_msg)
            db.commit()

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "content": str(e)
        }))
    finally:
        db.close()