import random
from typing import Dict, List, Any
from app.models.shared import BaseModel

class Message(BaseModel):
    sender_id: str
    receiver_id: str
    type: str # vote_request, vote_response, heartbeat, append_entries
    term: int
    payload: Dict[str, Any]
    timestamp: float

class CommunicationService:
    def __init__(self, drop_rate: float = 0.0):
        self.drop_rate = drop_rate
        self.inboxes: Dict[str, List[Message]] = {}

    def register_node(self, node_id: str):
        if node_id not in self.inboxes:
            self.inboxes[node_id] = []

    def send_message(self, message: Message):
        # Simulating Packet Loss
        if random.random() < self.drop_rate:
            # Packet dropped
            return

        if message.receiver_id in self.inboxes:
            self.inboxes[message.receiver_id].append(message)
    
    def broadcast(self, sender_id: str, all_ids: List[str], message_template: Message):
        for rx_id in all_ids:
            if rx_id != sender_id:
                msg = message_template.model_copy()
                msg.receiver_id = rx_id
                self.send_message(msg)

    def get_messages(self, node_id: str) -> List[Message]:
        if node_id not in self.inboxes:
            return []
        msgs = self.inboxes[node_id]
        self.inboxes[node_id] = [] # Clear inbox after reading
        return msgs
