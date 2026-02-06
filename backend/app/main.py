from fastapi import FastAPI, BackgroundTasks, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import uvicorn

from app.core.simulation import SimulationManager
from app.models.shared import DroneState, Vector3
from app.api import routes
from app.api.websocket import websocket_endpoint

# Global Simulation Instance
sim_manager = SimulationManager(drone_count=10)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Run simulation in background task
    task = asyncio.create_task(sim_manager.run_loop())
    yield
    # Shutdown
    sim_manager.stop()
    await task

app = FastAPI(title="Swarm Coordinator", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API router
app.include_router(routes.router)

# Set simulation manager for API routes
routes.set_simulation_manager(sim_manager)

@app.get("/")
async def root():
    return {"message": "Swarm Coordinator API is running", "drones_active": len(sim_manager.agents)}

@app.get("/drones", response_model=list[DroneState])
async def get_drones():
    return [agent.state for agent in sim_manager.agents.values()]

@app.post("/mission/target")
async def set_target(target: Vector3):
    # For now, simplistic: update target for ALL drones
    for agent in sim_manager.agents.values():
        agent.current_target = target
    return {"message": "Target updated"}

@app.websocket("/ws")
async def websocket_route(websocket: WebSocket):
    """WebSocket endpoint for real-time drone state streaming."""
    await websocket_endpoint(websocket, sim_manager)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
