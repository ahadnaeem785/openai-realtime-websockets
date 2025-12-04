import asyncio
import json
import websockets
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os
load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
REALTIME_URL = os.getenv("REALTIME_URL")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# -------------------------------
# Serve testing.html
# -------------------------------
@app.get("/")
async def serve_html():
    return FileResponse("testing.html")


# -------------------------------
# Serve AudioWorklet file
# -------------------------------
@app.get("/pcm-player.js")
async def serve_worklet():
    return FileResponse("pcm-player.js", media_type="application/javascript")


# -------------------------------
# WebSocket Realtime Bridge
# -------------------------------
@app.websocket("/ws/test")
async def ws_handler(websocket: WebSocket):
    await websocket.accept()
    print("🌐 Browser connected.")

    print("🔗 Connecting to OpenAI…")
    oai = await websockets.connect(
        REALTIME_URL,
        extra_headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "OpenAI-Beta": "realtime=v1",
        },
        ping_interval=None
    )
    print("🤖 Connected to OpenAI!")

    async def browser_to_openai():
        async for msg in websocket.iter_text():
            print("➡️ Browser → OpenAI:", msg[:160])
            await oai.send(msg)

    async def openai_to_browser():
        async for msg in oai:
            print("🤖 OpenAI → Browser RAW:", msg[:200])
            await websocket.send_text(msg)

    await asyncio.gather(browser_to_openai(), openai_to_browser())






