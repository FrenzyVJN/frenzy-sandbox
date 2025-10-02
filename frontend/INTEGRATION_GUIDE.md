# VM Nexus - Next.js Frontend Integration

## 🚀 Overview

This Next.js frontend provides a modern, neon-styled interface for managing virtual machines through the VM Manager API. It includes full integration with Guacamole for web-based VM access.

## 🏗️ Architecture

```
frontend/
├── app/
│   ├── api/                    # Next.js API routes (proxy to backend)
│   │   ├── health/
│   │   └── vms/
│   ├── lib/
│   │   └── vm-service.ts       # TypeScript service layer
│   ├── globals.css
│   ├── layout.tsx
│   └── page.tsx               # Main VM management interface
├── .env.local                 # Environment configuration
└── package.json
```

## 🔧 Setup Instructions

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Environment Configuration
The `.env.local` file is already configured:
```env
VM_API_BASE=http://localhost:8000
```

### 3. Start the Development Server
```bash
npm run dev
```

The frontend will be available at: `http://localhost:3000`

## 📡 API Integration

### Next.js API Routes
The frontend includes proxy API routes that forward requests to your VM Manager backend:

- **GET** `/api/health` → Health check
- **GET** `/api/vms` → List all VMs
- **POST** `/api/vms` → Create new VM
- **GET** `/api/vms/[id]` → Get VM details
- **DELETE** `/api/vms/[id]` → Delete VM
- **POST** `/api/vms/[id]/stop` → Stop VM

### TypeScript Service Layer
The `vm-service.ts` provides type-safe API interactions:

```typescript
import { vmService } from './lib/vm-service';

// Create a VM
const newVM = await vmService.createVM();

// List all VMs
const vms = await vmService.listVMs();

// Delete a VM
await vmService.deleteVM(vmId);
```

## 🎨 Features

### Real-time VM Management
- **Create VMs**: One-click VM creation with automatic Guacamole integration
- **Live Status**: Real-time connection status indicators
- **VM Grid**: Visual grid showing all VMs with status indicators
- **Auto-refresh**: Automatic VM list updates after operations

### Guacamole Integration
- **Auto-open**: New VMs automatically open in Guacamole
- **One-click Access**: Direct access buttons for running VMs
- **Connection Status**: Visual indicators for VM connectivity

### Error Handling
- **Connection Monitoring**: Real-time backend connectivity checks
- **User Feedback**: Clear error messages and loading states
- **Graceful Degradation**: UI adapts when services are offline

## 🎯 User Interface

### Design Features
- **Neon/Gradient Theme**: Modern cyberpunk aesthetic
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Smooth Animations**: CSS transitions and hover effects
- **Status Indicators**: Color-coded VM status (running, stopped, creating)

### VM Cards
Each VM displays:
- **VM ID** (first 8 characters)
- **Status** with color coding
- **VNC Port** information
- **Process ID** (if running)
- **Action Buttons** (Access, Stop, Delete)

---

**Happy coding! 🚀** Your VM management interface is now fully integrated and ready to use!