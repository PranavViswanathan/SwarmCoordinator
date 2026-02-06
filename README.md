# SwarmCoordinator

A drone swarm coordination system with Raft consensus algorithm, real-time 3D visualization, and mission control.

## Features

- **Distributed Consensus**: Raft algorithm implementation for leader election and fault tolerance
- **Real-time 3D Visualization**: Interactive Three.js visualization of drone swarm
- **Mission Control**: Dynamic formation changes (grid, circle, random) and target assignment
- **Physics Simulation**: Artificial Potential Fields for collision avoidance and flocking
- **WebSocket Streaming**: Real-time drone state updates at 10Hz
- **REST API**: Comprehensive endpoints for drone management and mission control

## Architecture

```
SwarmCoordinator/
├── backend/          # FastAPI backend with simulation engine
│   ├── app/
│   │   ├── agents/   # Drone agent with Raft consensus
│   │   ├── api/      # REST and WebSocket endpoints
│   │   ├── core/     # Physics engine, simulation manager, formations
│   │   ├── models/   # Pydantic data models
│   │   └── services/ # Communication service
│   └── tests/        # Unit and integration tests
└── frontend/         # Next.js + Three.js frontend
    ├── components/   # React components (DroneScene, ControlPanel, etc.)
    ├── hooks/        # Custom hooks (useWebSocket)
    └── app/          # Next.js 14 app router
```

## Quick Start

The easiest way to run the entire system:

```bash
./start.sh
```

To stop all services:

```bash
./stop.sh
```

That's it! The system will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Manual Setup

If you prefer to run services individually:

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m app.main
```

The backend will start on `http://localhost:8000`

- API documentation: `http://localhost:8000/docs`
- WebSocket endpoint: `ws://localhost:8000/ws`

### Frontend

```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

The frontend will start on `http://localhost:3000`

## API Endpoints

### REST API

- `GET /api/drones` - Get all drone states
- `GET /api/drones/{drone_id}` - Get specific drone
- `POST /api/mission/target` - Set target position
- `POST /api/mission/formation` - Change formation (grid/circle/random)
- `GET /api/raft/status` - Get Raft consensus state
- `GET /api/raft/leader` - Get current leader info
- `GET /api/metrics` - Get simulation metrics

### WebSocket

- `ws://localhost:8000/ws` - Real-time drone state streaming (10Hz)

## Development Workflow

1. **Start Backend**:
   ```bash
   cd backend && python -m app.main
   ```

2. **Start Frontend**:
   ```bash
   cd frontend && npm run dev
   ```

3. **Access Application**:
   - Frontend: `http://localhost:3000`
   - API Docs: `http://localhost:8000/docs`

## Usage

### Setting Target Position

Use the Control Panel to set XYZ coordinates for the swarm target.

### Changing Formation

Click formation buttons (Grid/Circle/Random) to dynamically reorganize the swarm.

### Monitoring Raft Consensus

Watch the Raft Visualizer to see leader elections and term changes in real-time.

### 3D Visualization

- **Orbit**: Click and drag to rotate view
- **Pan**: Right-click and drag
- **Zoom**: Scroll wheel
- **Drone Colors**:
  - Gold: Leader
  - Orange: Candidate
  - Blue: Follower

## Configuration

### Backend (`backend/app/core/simulation.py`)

- `drone_count`: Number of drones (default: 10)
- `dt`: Simulation timestep in seconds (default: 0.1)
- `drop_rate`: Packet loss simulation (default: 0.1)

### Frontend (`.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
```

## Testing

```bash
cd backend
pytest tests/ -v --cov=app
```

## Deployment

### Docker Compose (Coming Soon)

```bash
docker-compose up
```

## License

MIT
