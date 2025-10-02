# VM Manager API Documentation

## 🚀 Overview

The VM Manager API provides a RESTful interface for creating, managing, and accessing virtual machines with integrated Guacamole web access. Each VM is automatically configured with VNC access and registered in Guacamole for web-based remote desktop access.

**Base URL:** `http://localhost:8000`

**Technologies:**
- FastAPI backend
- QEMU virtualization
- Guacamole integration for web access
- VNC for remote desktop

---

## 📋 Quick Start

### Prerequisites
1. Ensure the VM Manager API server is running on port 8000
2. Guacamole should be running on port 8080 (via Docker Compose)
3. A base VM image (`base.qcow2`) must exist in the server directory

### Basic Workflow
1. **Create VM** → Get VM ID and access URLs
2. **Access VM** → Use Guacamole web interface or VNC client
3. **Manage VMs** → List, stop, or delete as needed

---

## 🔗 API Endpoints

### 1. Health Check

**GET** `/health`

Check if the API server is running.

**Response:**
```json
{
  "status": "ok"
}
```

**Example:**
```bash
curl -X GET http://localhost:8000/health
```

---

### 2. Create Virtual Machine

**POST** `/api/vms`

Creates a new virtual machine with automatic Guacamole integration.

**Request Body:** None required

**Response:**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "vnc_port": 5902,
  "status": "creating",
  "guacamole_url": "http://localhost:8080/guacamole/#/client/123",
  "access_info": {
    "vnc_direct": "vnc://localhost:5902",
    "guacamole_web": "http://localhost:8080/guacamole/#/client/123",
    "note": "VM may take 30-60 seconds to fully boot"
  }
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/vms \
  -H "Content-Type: application/json"
```

**Frontend Integration:**
```javascript
const createVM = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/vms', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    const vm = await response.json();
    
    // Open Guacamole in new tab
    window.open(vm.guacamole_url, '_blank');
    
    return vm;
  } catch (error) {
    console.error('Failed to create VM:', error);
  }
};
```

---

### 3. List All Virtual Machines

**GET** `/api/vms`

Retrieves a list of all managed virtual machines.

**Response:**
```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "vnc_port": 5902,
    "disk_image": "vm-a1b2c3d4-e5f6-7890-abcd-ef1234567890.qcow2",
    "process_pid": 12345,
    "status": "running",
    "guacamole_url": "http://localhost:8080/guacamole/#/client/123"
  },
  {
    "id": "b2c3d4e5-f6g7-8901-bcde-f23456789012",
    "vnc_port": 5903,
    "disk_image": "vm-b2c3d4e5-f6g7-8901-bcde-f23456789012.qcow2",
    "process_pid": 12346,
    "status": "running",
    "guacamole_url": "http://localhost:8080/guacamole/#/client/124"
  }
]
```

**Example:**
```bash
curl -X GET http://localhost:8000/api/vms
```

**Frontend Integration:**
```javascript
const listVMs = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/vms');
    const vms = await response.json();
    return vms;
  } catch (error) {
    console.error('Failed to list VMs:', error);
    return [];
  }
};
```

---

### 4. Get Virtual Machine Details

**GET** `/api/vms/{vm_id}`

Retrieves detailed information about a specific virtual machine.

**Parameters:**
- `vm_id` (string): The unique identifier of the VM

**Response:**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "vnc_port": 5902,
  "disk_image": "vm-a1b2c3d4-e5f6-7890-abcd-ef1234567890.qcow2",
  "process_pid": 12345,
  "status": "running",
  "guacamole_url": "http://localhost:8080/guacamole/#/client/123"
}
```

**Example:**
```bash
curl -X GET http://localhost:8000/api/vms/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

**Frontend Integration:**
```javascript
const getVMDetails = async (vmId) => {
  try {
    const response = await fetch(`http://localhost:8000/api/vms/${vmId}`);
    if (!response.ok) {
      throw new Error('VM not found');
    }
    const vm = await response.json();
    return vm;
  } catch (error) {
    console.error('Failed to get VM details:', error);
    return null;
  }
};
```

---

### 5. Stop Virtual Machine

**POST** `/api/vms/{vm_id}/stop`

Stops a running virtual machine without deleting its disk image.

**Parameters:**
- `vm_id` (string): The unique identifier of the VM

**Response:**
```json
{
  "message": "VM a1b2c3d4-e5f6-7890-abcd-ef1234567890 stopped successfully",
  "status": "stopped"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/vms/a1b2c3d4-e5f6-7890-abcd-ef1234567890/stop
```

**Frontend Integration:**
```javascript
const stopVM = async (vmId) => {
  try {
    const response = await fetch(`http://localhost:8000/api/vms/${vmId}/stop`, {
      method: 'POST',
    });
    const result = await response.json();
    return result;
  } catch (error) {
    console.error('Failed to stop VM:', error);
  }
};
```

---

### 6. Delete Virtual Machine

**DELETE** `/api/vms/{vm_id}`

Permanently deletes a virtual machine, including its disk image and Guacamole connection.

**Parameters:**
- `vm_id` (string): The unique identifier of the VM

**Response:**
```json
{
  "message": "VM a1b2c3d4-e5f6-7890-abcd-ef1234567890 deleted successfully"
}
```

**Example:**
```bash
curl -X DELETE http://localhost:8000/api/vms/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

**Frontend Integration:**
```javascript
const deleteVM = async (vmId) => {
  try {
    const response = await fetch(`http://localhost:8000/api/vms/${vmId}`, {
      method: 'DELETE',
    });
    const result = await response.json();
    return result;
  } catch (error) {
    console.error('Failed to delete VM:', error);
  }
};
```

---

## 🎯 Frontend Integration Examples

### React Component Example

```jsx
import React, { useState, useEffect } from 'react';

const VMManager = () => {
  const [vms, setVMs] = useState([]);
  const [loading, setLoading] = useState(false);

  const API_BASE = 'http://localhost:8000';

  // Load VMs on component mount
  useEffect(() => {
    loadVMs();
  }, []);

  const loadVMs = async () => {
    try {
      const response = await fetch(`${API_BASE}/api/vms`);
      const vmsData = await response.json();
      setVMs(vmsData);
    } catch (error) {
      console.error('Failed to load VMs:', error);
    }
  };

  const createVM = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/vms`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
      });
      const newVM = await response.json();
      
      // Refresh VM list
      await loadVMs();
      
      // Open Guacamole in new tab
      if (newVM.guacamole_url) {
        window.open(newVM.guacamole_url, '_blank');
      }
    } catch (error) {
      console.error('Failed to create VM:', error);
    } finally {
      setLoading(false);
    }
  };

  const deleteVM = async (vmId) => {
    try {
      await fetch(`${API_BASE}/api/vms/${vmId}`, {
        method: 'DELETE',
      });
      // Refresh VM list
      await loadVMs();
    } catch (error) {
      console.error('Failed to delete VM:', error);
    }
  };

  const accessVM = (vm) => {
    if (vm.guacamole_url) {
      window.open(vm.guacamole_url, '_blank');
    }
  };

  return (
    <div className="vm-manager">
      <div className="controls">
        <button 
          onClick={createVM} 
          disabled={loading}
          className="create-btn"
        >
          {loading ? 'Creating...' : 'Create VM'}
        </button>
      </div>

      <div className="vm-list">
        {vms.map((vm) => (
          <div key={vm.id} className="vm-card">
            <h3>VM {vm.id.slice(0, 8)}</h3>
            <p>Status: {vm.status}</p>
            <p>VNC Port: {vm.vnc_port}</p>
            
            <div className="vm-actions">
              <button onClick={() => accessVM(vm)}>
                Access VM
              </button>
              <button onClick={() => deleteVM(vm.id)}>
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default VMManager;
```

### JavaScript Service Class

```javascript
class VMService {
  constructor(baseURL = 'http://localhost:8000') {
    this.baseURL = baseURL;
  }

  async request(endpoint, options = {}) {
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // VM Operations
  async createVM() {
    return this.request('/api/vms', { method: 'POST' });
  }

  async listVMs() {
    return this.request('/api/vms');
  }

  async getVM(vmId) {
    return this.request(`/api/vms/${vmId}`);
  }

  async stopVM(vmId) {
    return this.request(`/api/vms/${vmId}/stop`, { method: 'POST' });
  }

  async deleteVM(vmId) {
    return this.request(`/api/vms/${vmId}`, { method: 'DELETE' });
  }

  async healthCheck() {
    return this.request('/health');
  }

  // Utility methods
  openVMInGuacamole(vm) {
    if (vm.guacamole_url) {
      window.open(vm.guacamole_url, '_blank');
    }
  }

  getDirectVNCURL(vm) {
    return `vnc://localhost:${vm.vnc_port}`;
  }
}

// Usage
const vmService = new VMService();

// Create and access VM
vmService.createVM()
  .then(vm => {
    console.log('VM created:', vm);
    vmService.openVMInGuacamole(vm);
  })
  .catch(error => console.error('Failed to create VM:', error));
```

---

## ⚠️ Error Handling

### Common HTTP Status Codes

| Status Code | Description | Example Response |
|-------------|-------------|------------------|
| 200 | Success | `{"status": "ok"}` |
| 404 | VM Not Found | `{"detail": "VM not found."}` |
| 500 | Server Error | `{"detail": "Base image 'base.qcow2' not found."}` |

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Frontend Error Handling Example

```javascript
const handleAPIError = (error, operation) => {
  console.error(`${operation} failed:`, error);
  
  // Show user-friendly message
  const errorMessage = error.detail || error.message || 'An unexpected error occurred';
  
  // You can integrate with your notification system here
  showNotification(`Failed to ${operation.toLowerCase()}: ${errorMessage}`, 'error');
};

// Usage in API calls
try {
  const vm = await vmService.createVM();
} catch (error) {
  handleAPIError(error, 'Create VM');
}
```

---

## 🌐 Access Methods

### 1. Web Browser (Recommended)
- **URL:** Use the `guacamole_url` from API responses
- **Login:** `guacadmin` / `guacadmin` (if prompted)
- **Benefits:** No additional software required, works on any device

### 2. VNC Client
- **URL:** `vnc://localhost:{vnc_port}`
- **Software:** Any VNC viewer (RealVNC, TightVNC, etc.)
- **Benefits:** Native performance, full-screen support

### 3. Guacamole Dashboard
- **URL:** http://localhost:8080/guacamole
- **Login:** `guacadmin` / `guacadmin`
- **Benefits:** Centralized management of all connections

---

## 📚 Integration Notes

### CORS Configuration
The API is configured to allow all origins for development. In production, update the CORS settings:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Restrict to your domain
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
```

### Security Considerations
- The current setup uses default Guacamole credentials
- VNC connections have no password protection
- Consider implementing authentication for production use

### Performance Notes
- VMs take 30-60 seconds to fully boot
- Each VM uses 2GB RAM and 2 CPU cores
- VNC ports start at 5902 and increment

### Monitoring VM Status
VMs return status information, but for real-time monitoring, consider:
- Polling the `/api/vms` endpoint periodically
- Implementing WebSocket connections for live updates
- Checking VM process health via the `process_pid` field

---

## 🔧 Development Tips

### Testing API Endpoints
```bash
# Quick health check
curl http://localhost:8000/health

# Create and test a VM
VM_ID=$(curl -s -X POST http://localhost:8000/api/vms | jq -r '.id')
echo "Created VM: $VM_ID"

# List all VMs
curl -s http://localhost:8000/api/vms | jq

# Clean up
curl -X DELETE http://localhost:8000/api/vms/$VM_ID
```

### Frontend Development Workflow
1. Start the VM Manager API server
2. Start Guacamole (Docker Compose)
3. Implement frontend components using the service class
4. Test create/delete workflows
5. Verify Guacamole integration

---

## 📞 Support

For questions or issues:
1. Check the API health endpoint: `/health`
2. Verify Guacamole is running on port 8080
3. Ensure the base VM image exists
4. Check server logs for detailed error messages

**Happy coding! 🚀**