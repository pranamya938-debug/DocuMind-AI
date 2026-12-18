"""Optional Langfuse callback setup."""
import uuid
from src.config import LANGFUSE_HOST, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY

def make_callback():
    if not LANGFUSE_PUBLIC_KEY or not LANGFUSE_SECRET_KEY:
        return [], None, "not configured"
    session_id = str(uuid.uuid4())
    try:
        from langfuse.langchain import CallbackHandler
        return [CallbackHandler()], session_id, "configured"
    except Exception as exc:
        return [], session_id, f"unavailable: {type(exc).__name__}"
