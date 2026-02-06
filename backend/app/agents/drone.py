import random
import time
from typing import List, Optional
from app.models.shared import DroneState, Vector3, LogEntry, RaftState
from app.core.physics import PhysicsEngine
from app.services.comms import Message

class DroneAgent:
    def __init__(self, drone_id: str, initial_pos: Vector3, physics: PhysicsEngine):
        self.id = drone_id
        self.physics = physics
        self.state = DroneState(
            id=drone_id,
            position=initial_pos,
            velocity=Vector3(x=0, y=0, z=0),
            battery=100.0,
            role="follower",
            status="idle"
        )
        
        # Raft State
        self.raft = RaftState(
            current_term=0,
            voted_for=None,
            commit_index=0,
            last_applied=0
        )
        self.log: List[LogEntry] = []
        
        # Raft Timers & Peers
        self.peers: List[str] = []
        self.election_timeout_duration = random.uniform(3.0, 5.0) # Seconds
        self.last_heartbeat_received = time.time()
        self.last_action_time = 0.0 # For leader sending heartbeats
        self.heartbeat_interval = 1.0 
        
        self.votes_received = 0
        
        self.current_target = initial_pos 
        self.outgoing_messages: List[Message] = []

    def set_peers(self, peers: List[str]):
        self.peers = [p for p in peers if p != self.id]

    def update(self, dt: float, neighbors_pos: List[Vector3]):
        # 1. Physics & Motion
        force = self.physics.calculate_forces(self.state.position, neighbors_pos, self.current_target)
        new_pos, new_vel = self.physics.update_kinematics(self.state.position, self.state.velocity, force, dt)
        self.state.position = new_pos
        self.state.velocity = new_vel
        self.state.battery = max(0, self.state.battery - (0.01 * dt))

        # 2. Raft Logic
        now = time.time()
        
        if self.state.role == "leader":
            # Send Heartbeats
            if now - self.last_action_time >= self.heartbeat_interval:
                self.send_heartbeats()
                self.last_action_time = now
                
        elif self.state.role in ["follower", "candidate"]:
            # Check for election timeout
            if now - self.last_heartbeat_received > self.election_timeout_duration:
                print(f"{self.id} election timeout! Becoming candidate.")
                self.start_election()

    def process_message(self, msg: Message):
        now = time.time()
        
        # Rule for all servers: If RPC request or response contains term T > currentTerm:
        # set currentTerm = T, convert to follower
        if msg.term > self.raft.current_term:
            self.raft.current_term = msg.term
            self.state.role = "follower"
            self.raft.voted_for = None
            
        if msg.type == "vote_request":
            self.handle_vote_request(msg)
        elif msg.type == "vote_response":
            self.handle_vote_response(msg)
        elif msg.type == "append_entries":
            self.handle_append_entries(msg)

    def start_election(self):
        self.state.role = "candidate"
        self.raft.current_term += 1
        self.raft.voted_for = self.id
        self.votes_received = 1 # Vote for self
        self.last_heartbeat_received = time.time() # Reset timer
        
        # Send RequestVote to all
        print(f"{self.id} starting election for term {self.raft.current_term}")
        for peer in self.peers:
            self.send_message(
                peer, 
                "vote_request", 
                last_log_index=len(self.log) - 1,
                last_log_term=0 # Simplified
            )

    def handle_vote_request(self, msg: Message):
        # 1. Reply false if term < currentTerm
        if msg.term < self.raft.current_term:
            self.send_message(msg.sender_id, "vote_response", vote_granted=False)
            return

        # 2. If votedFor is null or candidateId, and candidate's log is at least as up-to-date as receiver's log, grant vote
        # Simplified log check for now
        if (self.raft.voted_for is None or self.raft.voted_for == msg.sender_id):
            self.raft.voted_for = msg.sender_id
            self.last_heartbeat_received = time.time() # Reset election timer
            print(f"{self.id} voted for {msg.sender_id} in term {self.raft.current_term}")
            self.send_message(msg.sender_id, "vote_response", vote_granted=True)
        else:
            self.send_message(msg.sender_id, "vote_response", vote_granted=False)

    def handle_vote_response(self, msg: Message):
        if self.state.role == "candidate" and msg.payload.get("vote_granted"):
            self.votes_received += 1
            # Check for majority
            if self.votes_received > (len(self.peers) + 1) / 2:
                self.become_leader()

    def become_leader(self):
        if self.state.role != "leader":
            print(f"{self.id} BECAME LEADER for term {self.raft.current_term}")
            self.state.role = "leader"
            self.send_heartbeats()

    def handle_append_entries(self, msg: Message):
        # 1. Reply false if term < currentTerm
        if msg.term < self.raft.current_term:
            return # Ignore
            
        self.last_heartbeat_received = time.time()
        self.state.role = "follower" # Confirm follower status
        
        # Simplified: Heartbeat logic only for now
        # TODO: Log replication

    def send_heartbeats(self):
        for peer in self.peers:
            self.send_message(peer, "append_entries")

    def send_message(self, receiver_id: str, type: str, **kwargs):
        msg = Message(
            sender_id=self.id,
            receiver_id=receiver_id,
            type=type,
            term=self.raft.current_term,
            payload=kwargs,
            timestamp=time.time()
        )
        self.outgoing_messages.append(msg)
