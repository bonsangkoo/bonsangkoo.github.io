from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
import asyncio
import json
import os
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime

from llm_service import LLMService
from revit_service import RevitService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Revit LLM UI", description="Interface for using LLMs with Revit")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
llm_service = LLMService()
revit_service = RevitService()

# Pydantic models
class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[datetime] = None

class CommandRequest(BaseModel):
    prompt: str
    context: Optional[str] = None
    llm_provider: str = "openai"  # openai, anthropic
    model: str = "gpt-4"

class CommandResponse(BaseModel):
    success: bool
    command: Optional[str] = None
    explanation: Optional[str] = None
    error: Optional[str] = None
    execution_result: Optional[Dict[str, Any]] = None

class RevitCommand(BaseModel):
    command_type: str
    parameters: Dict[str, Any]
    description: str

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Handle disconnected clients
                pass

manager = ConnectionManager()

@app.get("/")
async def root():
    return {"message": "Revit LLM UI API is running"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "revit_connected": revit_service.is_connected(),
        "llm_available": llm_service.is_available()
    }

@app.post("/api/generate-command", response_model=CommandResponse)
async def generate_command(request: CommandRequest):
    """Generate a Revit command using LLM based on user prompt"""
    try:
        logger.info(f"Generating command for prompt: {request.prompt}")
        
        # Get current Revit context if available
        revit_context = revit_service.get_current_context()
        
        # Generate command using LLM
        result = await llm_service.generate_revit_command(
            prompt=request.prompt,
            context=request.context or revit_context,
            provider=request.llm_provider,
            model=request.model
        )
        
        if result["success"]:
            return CommandResponse(
                success=True,
                command=result["command"],
                explanation=result["explanation"]
            )
        else:
            return CommandResponse(
                success=False,
                error=result["error"]
            )
            
    except Exception as e:
        logger.error(f"Error generating command: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/execute-command")
async def execute_command(command: RevitCommand):
    """Execute a command in Revit"""
    try:
        logger.info(f"Executing command: {command.command_type}")
        
        result = await revit_service.execute_command(
            command_type=command.command_type,
            parameters=command.parameters,
            description=command.description
        )
        
        # Broadcast result to connected WebSocket clients
        await manager.broadcast(json.dumps({
            "type": "command_executed",
            "result": result,
            "timestamp": datetime.now().isoformat()
        }))
        
        return result
        
    except Exception as e:
        logger.error(f"Error executing command: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/revit/status")
async def get_revit_status():
    """Get current Revit connection status and project info"""
    try:
        status = revit_service.get_status()
        return status
    except Exception as e:
        logger.error(f"Error getting Revit status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/revit/elements")
async def get_revit_elements(category: Optional[str] = None):
    """Get elements from current Revit project"""
    try:
        elements = revit_service.get_elements(category)
        return elements
    except Exception as e:
        logger.error(f"Error getting Revit elements: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat_with_llm(messages: List[ChatMessage], provider: str = "openai", model: str = "gpt-4"):
    """Chat with LLM for general assistance"""
    try:
        response = await llm_service.chat(
            messages=[{"role": msg.role, "content": msg.content} for msg in messages],
            provider=provider,
            model=model
        )
        return response
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
            elif message.get("type") == "command_request":
                # Process command request in background
                asyncio.create_task(process_websocket_command(websocket, message))
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket)

async def process_websocket_command(websocket: WebSocket, message: Dict[str, Any]):
    """Process command request from WebSocket"""
    try:
        # Send acknowledgment
        await websocket.send_text(json.dumps({
            "type": "command_processing",
            "status": "started"
        }))
        
        # Generate command
        result = await llm_service.generate_revit_command(
            prompt=message.get("prompt", ""),
            context=message.get("context"),
            provider=message.get("provider", "openai"),
            model=message.get("model", "gpt-4")
        )
        
        # Send result
        await websocket.send_text(json.dumps({
            "type": "command_generated",
            "result": result
        }))
        
    except Exception as e:
        logger.error(f"Error processing WebSocket command: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": str(e)
        }))

# Serve React frontend (when built)
if os.path.exists("dist"):
    app.mount("/", StaticFiles(directory="dist", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )