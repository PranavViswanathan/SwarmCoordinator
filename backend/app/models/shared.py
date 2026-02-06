from pydantic import BaseModel
from typing import List, Optional, Tuple, Literal
import time

class Vector3(BaseModel):
    x: float
    y: float
    z: float

class DroneState(BaseModel):
    id: str
    position: Vector3
    velocity: Vector3
    battery: float
    role: Literal["follower", "candidate", "leader"]
    status: Literal["idle", "mission", "return", "error"]
    last_heartbeat: float = 0.0

class MissionParams(BaseModel):
    area_size: Vector3
    drone_count: int
    formation: Literal["grid", "circle", "random"]

class LogEntry(BaseModel):
    term: int
    command: str

class RaftState(BaseModel):
    current_term: int
    voted_for: Optional[str]
    commit_index: int
    last_applied: int
    # Log is not included here to check size, accessed separately
