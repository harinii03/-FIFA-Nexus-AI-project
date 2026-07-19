from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
import logging
from typing import List

from database import engine, Base
import models
from routers import auth, telemetry, ai

# Initialize Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FIFA_Nexus_AI")

# Create database tables
try:
    models.Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Error creating database tables: {e}")

app = FastAPI(
    title="🏆 FIFA Nexus AI Stadium Operating System",
    description="Futuristic AI-powered command center API for the FIFA World Cup 2026",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(auth.router)
app.include_router(telemetry.router)
app.include_router(ai.router)

# WebSocket Connection Manager for Live Telemetry
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New client connected. Active connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Client disconnected. Active connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                self.disconnect(connection)

manager = ConnectionManager()

@app.get("/")
def get_root():
    return {
        "status": "online",
        "system": "FIFA Nexus OS",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Simulate live push metrics to client
        density = 65.0
        parking = 70.0
        food_queue = 240
        gate_queue = 90
        
        while True:
            # Shift telemetry simulation values
            density = min(100.0, max(0.0, density + (asyncio.get_event_loop().time() % 3 - 1.5) * 0.5))
            parking = min(100.0, max(0.0, parking + (asyncio.get_event_loop().time() % 5 - 2.5) * 0.3))
            food_queue = int(max(60, food_queue + (asyncio.get_event_loop().time() % 4 - 2) * 5))
            gate_queue = int(max(30, gate_queue + (asyncio.get_event_loop().time() % 2 - 1) * 3))

            data = {
                "crowdDensity": round(density, 1),
                "parkingOccupancy": round(parking, 1),
                "avgFoodQueueSeconds": food_queue,
                "avgEntryGateSeconds": gate_queue,
                "weather": "nominal"
            }
            
            await manager.send_personal_message(json.dumps(data), websocket)
            # Sleep 3 seconds before next telemetry frame
            await asyncio.sleep(3)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
