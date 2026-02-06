from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from app.models.shared import DroneState, Vector3, MissionParams
from app.core.simulation import SimulationManager

router = APIRouter(prefix="/api", tags=["api"])

# Global simulation reference (will be set in main.py)
sim_manager: SimulationManager = None


def set_simulation_manager(manager: SimulationManager):
    """Set the global simulation manager reference."""
    global sim_manager
    sim_manager = manager


@router.get("/drones", response_model=List[DroneState])
async def get_all_drones():
    """Get all drone states with detailed information."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    return [agent.state for agent in sim_manager.agents.values()]


@router.get("/drones/{drone_id}", response_model=DroneState)
async def get_drone(drone_id: str):
    """Get specific drone state by ID."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    if drone_id not in sim_manager.agents:
        raise HTTPException(status_code=404, detail=f"Drone {drone_id} not found")
    
    return sim_manager.agents[drone_id].state


@router.post("/mission/target")
async def set_target(target: Vector3):
    """Set target position for all drones."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    for agent in sim_manager.agents.values():
        agent.current_target = target
    
    return {
        "message": "Target updated successfully",
        "target": target.model_dump()
    }


@router.post("/mission/formation")
async def set_formation(params: Dict[str, Any]):
    """Change swarm formation (grid, circle, random)."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    formation_type = params.get("type", "grid")
    
    try:
        sim_manager.set_formation(formation_type)
        return {
            "message": f"Formation changed to {formation_type}",
            "formation": formation_type
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/raft/status")
async def get_raft_status():
    """Get Raft consensus state across swarm."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    return sim_manager.get_raft_status()


@router.get("/raft/leader")
async def get_leader():
    """Get current leader information."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    leaders = [
        agent for agent in sim_manager.agents.values()
        if agent.state.role == "leader"
    ]
    
    if not leaders:
        return {
            "leader_id": None,
            "message": "No leader elected"
        }
    
    leader = leaders[0]
    return {
        "leader_id": leader.id,
        "term": leader.raft.current_term,
        "position": leader.state.position.model_dump(),
        "battery": leader.state.battery
    }


@router.get("/metrics")
async def get_metrics():
    """Get simulation metrics (avg battery, positions, velocities)."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    return sim_manager.get_metrics()


@router.post("/simulation/start")
async def start_simulation():
    """Start the simulation if not already running."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation manager not initialized")
    
    if sim_manager.is_running:
        return {"message": "Simulation already running"}
    
    # Note: Starting handled by lifespan in main.py
    return {"message": "Simulation start requested"}


@router.post("/simulation/stop")
async def stop_simulation():
    """Stop the simulation."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    sim_manager.stop()
    return {"message": "Simulation stopped"}


@router.get("/simulation/status")
async def get_simulation_status():
    """Get simulation runtime status."""
    if not sim_manager:
        raise HTTPException(status_code=503, detail="Simulation not running")
    
    return {
        "is_running": sim_manager.is_running,
        "drone_count": len(sim_manager.agents),
        "dt": sim_manager.dt,
        "boundary": sim_manager.physics.boundary.model_dump()
    }
