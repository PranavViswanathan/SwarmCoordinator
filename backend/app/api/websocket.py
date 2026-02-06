import asyncio
import json
from fastapi import WebSocket, WebSocketDisconnect
from typing import Set
from app.core.simulation import SimulationManager


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.discard(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)


manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, sim_manager: SimulationManager):
    """
    WebSocket endpoint for real-time drone state streaming.
    
    Streams at 10Hz:
    - Drone positions, velocities, and states
    - Raft state changes (leader elections, term changes)
    - Critical events (low battery, lost drones)
    """
    await manager.connect(websocket)
    
    try:
        # Send initial state
        initial_state = {
            "type": "initial",
            "drones": [agent.state.model_dump() for agent in sim_manager.agents.values()],
            "raft_status": sim_manager.get_raft_status(),
            "metrics": sim_manager.get_metrics()
        }
        await websocket.send_json(initial_state)
        
        # Stream updates at 10Hz
        last_leader_id = None
        last_term = 0
        
        while sim_manager.is_running:
            # Collect drone states
            drone_states = []
            for agent in sim_manager.agents.values():
                drone_states.append({
                    "id": agent.id,
                    "position": agent.state.position.model_dump(),
                    "velocity": agent.state.velocity.model_dump(),
                    "battery": agent.state.battery,
                    "role": agent.state.role,
                    "status": agent.state.status
                })
            
            # Check for Raft events
            raft_status = sim_manager.get_raft_status()
            current_leader_id = raft_status.get("leader_id")
            current_term = raft_status.get("current_term", 0)
            
            # Detect leader changes
            events = []
            if current_leader_id != last_leader_id and current_leader_id is not None:
                events.append({
                    "type": "leader_elected",
                    "leader_id": current_leader_id,
                    "term": current_term
                })
                last_leader_id = current_leader_id
            
            # Detect term changes
            if current_term > last_term:
                events.append({
                    "type": "term_advanced",
                    "term": current_term
                })
                last_term = current_term
            
            # Check for low battery warnings
            for agent in sim_manager.agents.values():
                if agent.state.battery < 20.0 and agent.state.battery > 19.9:  # Trigger once
                    events.append({
                        "type": "low_battery",
                        "drone_id": agent.id,
                        "battery": agent.state.battery
                    })
            
            # Prepare update message
            update = {
                "type": "update",
                "timestamp": asyncio.get_event_loop().time(),
                "drones": drone_states,
                "raft_status": raft_status,
                "events": events
            }
            
            await websocket.send_json(update)
            
            # 10Hz update rate (100ms)
            await asyncio.sleep(0.1)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)
