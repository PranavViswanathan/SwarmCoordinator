import asyncio
import time
from typing import Dict, List, Any
from app.agents.drone import DroneAgent
from app.core.physics import PhysicsEngine
from app.core.formations import generate_formation
from app.models.shared import Vector3
from app.services.comms import CommunicationService
import numpy as np

class SimulationManager:
    def __init__(self, drone_count: int = 10):
        self.drone_count = drone_count
        self.dt = 0.1 # 100ms step
        self.physics = PhysicsEngine(boundary_size=Vector3(x=100, y=100, z=50))
        self.comms = CommunicationService(drop_rate=0.1) # 10% packet loss default
        
        self.agents: Dict[str, DroneAgent] = {}
        self.is_running = False
        
        # Initialize Drones
        all_ids = [f"drone_{i}" for i in range(drone_count)]
        for i in range(drone_count):
            d_id = f"drone_{i}"
            # Random start positions
            pos = Vector3(x=i*5.0, y=0.0, z=5.0) 
            agent = DroneAgent(d_id, pos, self.physics)
            agent.set_peers(all_ids) # Connect to peers
            self.agents[d_id] = agent
            self.comms.register_node(d_id)

    async def run_loop(self):
        self.is_running = True
        print("Simulation Started")
        while self.is_running:
            start_time = time.time()
            
            # 1. Update all Agents
            all_positions = [a.state.position for a in self.agents.values()]
            
            for agent in self.agents.values():
                # Get neighbors (simplification: all other drones are neighbors for now)
                neighbors = [p for p in all_positions if p != agent.state.position]
                
                # Update Motion & Logic
                agent.update(self.dt, neighbors)
                
                # Process Incoming Comms
                msgs = self.comms.get_messages(agent.id)
                for msg in msgs:
                    agent.process_message(msg)
                    
                # Process Outgoing Comms
                while agent.outgoing_messages:
                    msg = agent.outgoing_messages.pop(0)
                    self.comms.send_message(msg)

            # 2. Maintain loop rate
            elapsed = time.time() - start_time
            sleep_time = max(0, self.dt - elapsed)
            await asyncio.sleep(sleep_time)

    def stop(self):
        self.is_running = False
    
    def set_formation(self, formation_type: str):
        """
        Change swarm formation dynamically.
        
        Args:
            formation_type: One of "grid", "circle", "random"
        """
        positions = generate_formation(
            formation_type, 
            self.drone_count,
            boundary=self.physics.boundary
        )
        
        # Assign new target positions to each drone
        for i, (drone_id, agent) in enumerate(self.agents.items()):
            if i < len(positions):
                agent.current_target = positions[i]
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Calculate and return simulation metrics.
        
        Returns:
            Dictionary with average battery, positions, velocities, etc.
        """
        if not self.agents:
            return {
                "avg_battery": 0.0,
                "min_battery": 0.0,
                "max_battery": 0.0,
                "avg_speed": 0.0,
                "active_drones": 0
            }
        
        batteries = [agent.state.battery for agent in self.agents.values()]
        velocities = [agent.state.velocity for agent in self.agents.values()]
        speeds = [np.linalg.norm([v.x, v.y, v.z]) for v in velocities]
        
        return {
            "avg_battery": float(np.mean(batteries)),
            "min_battery": float(np.min(batteries)),
            "max_battery": float(np.max(batteries)),
            "avg_speed": float(np.mean(speeds)),
            "max_speed": float(np.max(speeds)),
            "active_drones": len(self.agents),
            "total_drones": self.drone_count
        }
    
    def get_raft_status(self) -> Dict[str, Any]:
        """
        Aggregate Raft state across all drones.
        
        Returns:
            Dictionary with current term, leader, role distribution, etc.
        """
        leaders = [a for a in self.agents.values() if a.state.role == "leader"]
        candidates = [a for a in self.agents.values() if a.state.role == "candidate"]
        followers = [a for a in self.agents.values() if a.state.role == "follower"]
        
        current_term = max(
            (agent.raft.current_term for agent in self.agents.values()),
            default=0
        )
        
        return {
            "current_term": current_term,
            "leader_id": leaders[0].id if leaders else None,
            "leader_count": len(leaders),
            "candidate_count": len(candidates),
            "follower_count": len(followers),
            "roles": {
                "leaders": [a.id for a in leaders],
                "candidates": [a.id for a in candidates],
                "followers": [a.id for a in followers]
            }
        }
