from configurations.db import chat_collection
from datetime import datetime, timezone
from langchain.schema import AIMessage
from agents.portfolio_agent import graph


def load_history(user_id: str):
    """Load user history from MongoDB."""
    try:
        record = chat_collection.find_one({"user_id": user_id})
        if record and "history" in record:
            return record["history"]
        return []
    except Exception as e:
        raise Exception(f"Error loading chat history: {e}")

def save_history(user_id: str, user_message: str, bot_messages):
    """Save user history to MongoDB."""
    try:
        messages =load_history(user_id)
        created_at_time=datetime.now(timezone.utc)
        messages.append({"role": "user", "content": user_message, "created_at":created_at_time})
        # If bot_messages is a dict returned by respond, extract the text
        if isinstance(bot_messages, dict) and "response" in bot_messages:
            bot_text = bot_messages.get("response", "")
        else:
            bot_text = bot_messages if isinstance(bot_messages, str) else ""
        messages.append({"role": "bot", "content": bot_text, "created_at":created_at_time})
        chat_collection.update_one({"user_id": user_id}, {"$set": {"history": messages}}, upsert=True)
    except Exception as e:
        raise Exception(f"Error saving chat history: {e}")

async def respond(user_id: str, user_message: str):
    try:
        config = {"configurable": {"thread_id": user_id}}
        combined_response = ""
        last_section = None
        for step in graph.stream(
            {"messages": [{"role": "user", "content": user_message}]},
            stream_mode="values",
            config=config,
            ):
            # Capture the latest current_section if present in state
            if isinstance(step, dict) and "current_section" in step and step["current_section"]:
                last_section = step["current_section"]
            if "messages" in step and step["messages"]:
                last_message = step["messages"][-1]
                if isinstance(last_message, AIMessage) and hasattr(last_message, "content"):
                    combined_response += last_message.content + "\n"
        return {"response": combined_response.strip(), "section": last_section}
    except Exception as e:
        raise Exception(f"Error generating response: {e}")