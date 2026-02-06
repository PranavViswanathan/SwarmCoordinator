import numpy as np
from app.models.shared import Vector3

class PhysicsEngine:
    def __init__(self, boundary_size: Vector3):
        self.boundary = boundary_size
        self.repulsion_radius = 5.0
        self.repulsion_strength = 20.0
        self.attraction_strength = 1.0
        self.max_velocity = 5.0

    def calculate_forces(self, agent_pos: Vector3, neighbors: list[Vector3], target_pos: Vector3) -> Vector3:
        """
        Calculates the net force vector based on Artificial Potential Fields.
        """
        pos = np.array([agent_pos.x, agent_pos.y, agent_pos.z])
        target = np.array([target_pos.x, target_pos.y, target_pos.z])
        
        # 1. Attractive Force (to target)
        # F_att = k * (target - pos)
        force = (target - pos) * self.attraction_strength
        
        # 2. Repulsive Force (from neighbors)
        # F_rep = k / distance^2
        for n_pos_vec in neighbors:
            n_pos = np.array([n_pos_vec.x, n_pos_vec.y, n_pos_vec.z])
            dist_vec = pos - n_pos
            distance = np.linalg.norm(dist_vec)
            
            if distance < self.repulsion_radius and distance > 0:
                repulsion = (dist_vec / distance) * (self.repulsion_strength / (distance**2))
                force += repulsion
                
        # 3. Boundary Repulsion (Ground and Walls)
        # keep z > 0
        if pos[2] < 2.0:
            force[2] += self.repulsion_strength * (2.0 - pos[2])
            
        return Vector3(x=float(force[0]), y=float(force[1]), z=float(force[2]))

    def update_kinematics(self, position: Vector3, velocity: Vector3, force: Vector3, dt: float) -> tuple[Vector3, Vector3]:
        """
        Updates position and velocity based on force and delta time.
        """
        vel = np.array([velocity.x, velocity.y, velocity.z])
        pos = np.array([position.x, position.y, position.z])
        acc = np.array([force.x, force.y, force.z]) # Mass = 1
        
        # Update velocity
        vel += acc * dt
        
        # Clamp velocity
        speed = np.linalg.norm(vel)
        if speed > self.max_velocity:
            vel = (vel / speed) * self.max_velocity
            
        # Update position
        pos += vel * dt
        
        # Boundary constraints (hard stop)
        pos[2] = max(0.0, pos[2])
        
        return (
            Vector3(x=float(pos[0]), y=float(pos[1]), z=float(pos[2])),
            Vector3(x=float(vel[0]), y=float(vel[1]), z=float(vel[2]))
        )
