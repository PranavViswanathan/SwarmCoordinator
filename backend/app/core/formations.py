import numpy as np
from typing import List
from app.models.shared import Vector3


def generate_grid(count: int, spacing: float = 10.0, boundary: Vector3 = Vector3(x=100, y=100, z=50)) -> List[Vector3]:
    """
    Generate grid formation positions.
    
    Args:
        count: Number of drones
        spacing: Distance between drones
        boundary: Boundary constraints
    
    Returns:
        List of Vector3 positions
    """
    positions = []
    grid_size = int(np.ceil(np.sqrt(count)))
    
    for i in range(count):
        row = i // grid_size
        col = i % grid_size
        
        x = col * spacing - (grid_size * spacing / 2)
        y = row * spacing - (grid_size * spacing / 2)
        z = 10.0  # Fixed altitude
        
        # Ensure within boundaries
        x = max(-boundary.x/2, min(boundary.x/2, x))
        y = max(-boundary.y/2, min(boundary.y/2, y))
        
        positions.append(Vector3(x=x, y=y, z=z))
    
    return positions


def generate_circle(count: int, radius: float = 30.0, altitude: float = 10.0) -> List[Vector3]:
    """
    Generate circular formation positions.
    
    Args:
        count: Number of drones
        radius: Radius of the circle
        altitude: Fixed Z altitude
    
    Returns:
        List of Vector3 positions
    """
    positions = []
    
    for i in range(count):
        angle = (2 * np.pi * i) / count
        x = radius * np.cos(angle)
        y = radius * np.sin(angle)
        z = altitude
        
        positions.append(Vector3(x=float(x), y=float(y), z=z))
    
    return positions


def generate_random(count: int, boundary: Vector3 = Vector3(x=100, y=100, z=50)) -> List[Vector3]:
    """
    Generate random formation positions within boundaries.
    
    Args:
        count: Number of drones
        boundary: Boundary constraints
    
    Returns:
        List of Vector3 positions
    """
    positions = []
    
    for _ in range(count):
        x = np.random.uniform(-boundary.x/2, boundary.x/2)
        y = np.random.uniform(-boundary.y/2, boundary.y/2)
        z = np.random.uniform(5.0, boundary.z/2)
        
        positions.append(Vector3(x=float(x), y=float(y), z=float(z)))
    
    return positions


def generate_formation(formation_type: str, count: int, **kwargs) -> List[Vector3]:
    """
    Generate formation positions based on type.
    
    Args:
        formation_type: One of "grid", "circle", "random"
        count: Number of drones
        **kwargs: Additional parameters for specific formations
    
    Returns:
        List of Vector3 positions
    """
    if formation_type == "grid":
        return generate_grid(count, **kwargs)
    elif formation_type == "circle":
        return generate_circle(count, **kwargs)
    elif formation_type == "random":
        return generate_random(count, **kwargs)
    else:
        raise ValueError(f"Unknown formation type: {formation_type}")
