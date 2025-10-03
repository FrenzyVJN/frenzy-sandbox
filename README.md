# VM Manager Platform

A comprehensive virtual machine management platform with web-based remote desktop access. This project combines Apache Guacamole for web-based remote desktop gateway, a FastAPI backend for VM lifecycle management, and a modern Next.js frontend.

## 🏗️ Architecture

- **Frontend**: Next.js with React Flow for VM visualization and management
- **Backend**: FastAPI server for VM lifecycle management (QEMU)
- **Remote Access**: Apache Guacamole for web-based remote desktop access
- **Database**: MariaDB for Guacamole configuration storage

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js (v18 or later)
- Python 3.8+
- QEMU (for VM management)

### Step 1: Guacamole Docker Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Start the Guacamole stack with Docker Compose:
```bash
docker-compose up -d
```

This will start:
- **MariaDB**: Database on port 3306
- **Guacd**: Guacamole daemon
- **Guacamole**: Web interface on port 8080

3. Verify Guacamole is running:
```bash
# Check container status
docker-compose ps

# Access Guacamole web interface
open http://localhost:8080/guacamole
```

**Default Guacamole Credentials:**
- Username: `guacadmin`
- Password: `guacadmin`

### Step 2: FastAPI Backend Setup

1. Navigate to the VMs directory:
```bash
cd ../vms
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure you have a base VM image:
```bash
# You should have base.qcow2 in the vms directory
# If not, create or copy your VM image here
ls -la base.qcow2
```

4. Start the FastAPI server:
```bash
python main.py
```

The API server will start on `http://localhost:8000`

**API Endpoints:**
- Health check: `GET /health`
- List VMs: `GET /vms`
- Create VM: `POST /vms`
- VM details: `GET /vms/{vm_id}`
- Start VM: `POST /vms/{vm_id}/start`
- Stop VM: `POST /vms/{vm_id}/stop`

### Step 3: Frontend Setup

1. Navigate to the frontend directory:
```bash
cd ../frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📖 Usage

### Creating and Managing VMs

1. **Access the Frontend**: Open `http://localhost:3000`

2. **Create a VM**: 
   - Use the interface to create a new VM
   - Each VM gets a unique VNC port and Guacamole connection

3. **Access VMs**:
   - **Web Access**: Through Guacamole at `http://localhost:8080/guacamole`
   - **Direct VNC**: Use any VNC client with the assigned port

4. **VM Management**:
   - Start/stop VMs through the frontend
   - Monitor VM status and resource usage
   - Delete VMs when no longer needed

### API Usage Examples

```bash
# Check API health
curl http://localhost:8000/health

# List all VMs
curl http://localhost:8000/vms

# Create a new VM
curl -X POST http://localhost:8000/vms \
  -H "Content-Type: application/json" \
  -d '{"name": "my-vm", "memory": "2G", "cpus": 2}'

# Start a VM
curl -X POST http://localhost:8000/vms/{vm_id}/start

# Stop a VM
curl -X POST http://localhost:8000/vms/{vm_id}/stop
```

## 🔧 Configuration

### Guacamole Configuration

Edit `backend/docker-compose.yml` to modify:
- Database credentials
- Port mappings
- Network settings

### Backend Configuration

In `vms/main.py`, you can modify:
- Guacamole connection settings
- VM default configurations
- VNC port ranges

### Frontend Configuration

The frontend automatically connects to:
- API: `http://localhost:8000`
- Guacamole: `http://localhost:8080`

## 🐳 Docker Services

The backend uses the following Docker containers:

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| guacdb | mariadb:10.9.5 | 3306 | Database for Guacamole |
| guacd | guacamole/guacd:1.5.5 | - | Guacamole daemon |
| guacamole | guacamole/guacamole:1.5.5 | 8080 | Web interface |

## 📁 Project Structure

```
├── README.md
├── backend/
│   ├── docker-compose.yml    # Guacamole stack
│   ├── commands.txt          # QEMU reference commands
│   └── init/
│       └── initdb.sql        # Database initialization
├── frontend/
│   ├── package.json          # Next.js dependencies
│   ├── app/                  # Next.js app directory
│   │   ├── api/              # API routes
│   │   └── components/       # React components
│   └── lib/                  # Utility libraries
└── vms/
    ├── main.py               # FastAPI server
    ├── requirements.txt      # Python dependencies
    └── base.qcow2           # Base VM image
```

## 🛠️ Development

### Starting Development Environment

1. Start Guacamole:
```bash
cd backend && docker-compose up -d
```

2. Start API server:
```bash
cd vms && uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

3. Start frontend:
```bash
cd frontend && npm run dev
```

### Building for Production

Frontend:
```bash
cd frontend
npm run build
npm start
```

## 🔍 Troubleshooting

### Common Issues

1. **Guacamole not accessible**: Ensure Docker containers are running
2. **VM creation fails**: Check that `base.qcow2` exists in the vms directory
3. **Frontend API errors**: Verify the FastAPI server is running on port 8000
4. **VNC connection issues**: Check firewall settings and port availability

### Checking Service Status

```bash
# Check Docker services
cd backend && docker-compose ps

# Check API server
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000
```

## 📝 License

This project is for development and testing purposes.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request