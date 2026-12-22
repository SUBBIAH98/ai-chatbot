import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from chatbot import ChatBot, ChatMessage
from config import load_settings

app = FastAPI(title="AI Chatbot API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_bot: ChatBot | None = None


def get_bot() -> ChatBot:
    global _bot
    if _bot is None:
        _bot = ChatBot(load_settings())
    return _bot


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    system_prompt: str = "You are a concise, helpful engineering assistant."
    max_history: int = Field(default=20, ge=0, le=100)


@app.post("/chat/stream")
def chat_stream(req: ChatRequest) -> StreamingResponse:
    def event_generator():
        try:
            for token in get_bot().stream_reply(
                req.messages,
                system_prompt=req.system_prompt,
                max_history=req.max_history,
            ):
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )