# Network Lab Documentation - Task 2

## 🌐 Overview

The Network Lab functionality extends the VM Manager to support complex network topologies. Task 2 specifically implements a basic routed network with a Cisco router and two Linux PCs in different subnets.

**Base URL:** `http://localhost:8000`

---

## 🏗️ Task 2 Network Topology

### Network Architecture
```
PC1 (192.168.1.2) ──── [GigE0/0] Router [GigE0/1] ──── PC2 (192.168.2.2)
                         192.168.1.1    192.168.2.1
                         
Network 1: 192.168.1.0/24          Network 2: 192.168.2.0/24
```

### Device Configuration

| Device | Interface | IP Address | Subnet Mask | Network |
|--------|-----------|------------|-------------|---------|
| Router | GigabitEthernet0/0 | 192.168.1.1 | 255.255.255.0 | 192.168.1.0/24 |
| Router | GigabitEthernet0/1 | 192.168.2.1 | 255.255.255.0 | 192.168.2.0/24 |
| Linux PC1 | eth0 | 192.168.1.2 | 255.255.255.0 | 192.168.1.0/24 |
| Linux PC2 | eth0 | 192.168.2.2 | 255.255.255.0 | 192.168.2.0/24 |

---

## 🔗 Network Lab API Endpoints

### 1. Create Task 2 Lab

**POST** `/api/labs/task2`

Creates a complete Task 2 network lab with router and two PCs.

**Response:**
```json
{
  "id": "lab-uuid",
  "name": "Task 2 - Basic Routed Network",
  "description": "Cisco Router with two Linux PCs in different subnets",
  "status": "stopped",
  "devices": [
    {
      "id": "router-12345678",
      "name": "Cisco Router",
      "type": "router",
      "vnc_port": 5910,
      "status": "stopped",
      "interfaces": [
        {
          "name": "GigabitEthernet0/0",
          "ip": "192.168.1.1",
          "subnet": "255.255.255.0",
          "network": "192.168.1.0/24"
        },
        {
          "name": "GigabitEthernet0/1",
          "ip": "192.168.2.1",
          "subnet": "255.255.255.0",
          "network": "192.168.2.0/24"
        }
      ]
    },
    {
      "id": "pc1-12345678",
      "name": "Linux PC1",
      "type": "pc",
      "vnc_port": 5911,
      "status": "stopped",
      "interfaces": [
        {
          "name": "eth0",
          "ip": "192.168.1.2",
          "subnet": "255.255.255.0",
          "network": "192.168.1.0/24"
        }
      ]
    },
    {
      "id": "pc2-12345678",
      "name": "Linux PC2",
      "type": "pc",
      "vnc_port": 5912,
      "status": "stopped",
      "interfaces": [
        {
          "name": "eth0",
          "ip": "192.168.2.2",
          "subnet": "255.255.255.0",
          "network": "192.168.2.0/24"
        }
      ]
    }
  ],
  "networks": ["192.168.1.0/24", "192.168.2.0/24"],
  "access_info": {
    "note": "Use VNC ports to access devices. Configure as per the provided script.",
    "config_endpoint": "/api/labs/lab-uuid/config"
  }
}
```

### 2. List Network Labs

**GET** `/api/labs`

**Response:**
```json
[
  {
    "id": "lab-uuid",
    "name": "Task 2 - Basic Routed Network",
    "description": "Cisco Router with two Linux PCs in different subnets",
    "status": "running",
    "device_count": 3,
    "networks": ["192.168.1.0/24", "192.168.2.0/24"],
    "created_at": "2024-11-04 10:30:00"
  }
]
```

### 3. Get Lab Details

**GET** `/api/labs/{lab_id}`

Returns detailed information about a specific lab including all devices and their current status.

### 4. Start Lab

**POST** `/api/labs/{lab_id}/start`

Starts all devices in the lab in the correct order (router first, then PCs).

**Response:**
```json
{
  "message": "Lab Task 2 - Basic Routed Network started successfully",
  "status": "running",
  "devices": [
    {
      "id": "router-12345678",
      "name": "Cisco Router",
      "status": "running",
      "vnc_port": 5910,
      "vnc_url": "vnc://localhost:5910"
    },
    {
      "id": "pc1-12345678",
      "name": "Linux PC1",
      "status": "running",
      "vnc_port": 5911,
      "vnc_url": "vnc://localhost:5911"
    },
    {
      "id": "pc2-12345678",
      "name": "Linux PC2",
      "status": "running",
      "vnc_port": 5912,
      "vnc_url": "vnc://localhost:5912"
    }
  ]
}
```

### 5. Stop Lab

**POST** `/api/labs/{lab_id}/stop`

Stops all devices and cleans up network bridges.

### 6. Delete Lab

**DELETE** `/api/labs/{lab_id}`

Permanently deletes the lab and all associated resources.

### 7. Get Configuration Script

**GET** `/api/labs/{lab_id}/config`

Returns a text configuration script with all the commands needed to configure the lab.

---

## 🛠️ Configuration Instructions

### Router Configuration (Cisco IOS)

Connect to the router via VNC and execute these commands:

```cisco
enable
configure terminal

! Configure GigabitEthernet0/0 (Network 192.168.1.0/24)
interface GigabitEthernet0/0
ip address 192.168.1.1 255.255.255.0
no shutdown
exit

! Configure GigabitEthernet0/1 (Network 192.168.2.0/24)
interface GigabitEthernet0/1
ip address 192.168.2.1 255.255.255.0
no shutdown
exit

! Enable IP routing
ip routing

! Save configuration
write memory
exit
```

### Linux PC Configuration

#### PC1 Configuration (192.168.1.2)
```bash
sudo ip addr add 192.168.1.2/24 dev eth0
sudo ip link set eth0 up
sudo ip route add default via 192.168.1.1

# Test connectivity
ping 192.168.1.1    # Ping gateway
ping 192.168.2.2    # Ping PC2 (should work after router config)
```

#### PC2 Configuration (192.168.2.2)
```bash
sudo ip addr add 192.168.2.2/24 dev eth0
sudo ip link set eth0 up
sudo ip route add default via 192.168.2.1

# Test connectivity
ping 192.168.2.1    # Ping gateway
ping 192.168.1.2    # Ping PC1 (should work after router config)
```

---

## 🧪 Testing Connectivity

### Step-by-Step Testing

1. **Start the Lab**
   ```bash
   curl -X POST http://localhost:8000/api/labs/{lab_id}/start
   ```

2. **Configure Router** (via VNC on port 5910)
   - Execute the Cisco IOS commands above
   - Verify interfaces are up: `show ip interface brief`

3. **Configure PC1** (via VNC on port 5911)
   - Execute Linux configuration commands
   - Test local connectivity: `ping 192.168.1.1`

4. **Configure PC2** (via VNC on port 5912)
   - Execute Linux configuration commands
   - Test local connectivity: `ping 192.168.2.1`

5. **Test Inter-Subnet Routing**
   - From PC1: `ping 192.168.2.2`
   - From PC2: `ping 192.168.1.2`
   - Both should succeed if routing is configured correctly

### Expected Results

✅ **Successful Tests:**
- PC1 → Router GigE0/0 (192.168.1.1)
- PC2 → Router GigE0/1 (192.168.2.1)
- PC1 → PC2 (192.168.2.2) via router
- PC2 → PC1 (192.168.1.2) via router

❌ **Should Fail (without routing):**
- Direct PC1 → PC2 communication (different subnets)

---

## 🎯 Frontend Integration

### React Component Usage

```jsx
import { NetworkLabComponent } from './components/NetworkLab';

function App() {
  const [showNetworkLab, setShowNetworkLab] = useState(false);

  return (
    <div>
      <button onClick={() => setShowNetworkLab(true)}>
        Open Network Labs
      </button>
      
      {showNetworkLab && (
        <NetworkLabComponent onClose={() => setShowNetworkLab(false)} />
      )}
    </div>
  );
}
```

### Service Usage

```javascript
import { networkLabService } from './lib/network-lab-service';

// Create Task 2 lab
const lab = await networkLabService.createTask2Lab();

// Start the lab
await networkLabService.startLab(lab.id);

// Get configuration script
const config = await networkLabService.getLabConfig(lab.id);

// Access device via VNC
const router = lab.devices.find(d => d.type === 'router');
networkLabService.openDeviceVNC(router);
```

---

## 🔧 Technical Implementation

### Network Bridges

The system automatically creates Linux bridges for network isolation:

- `br-{router-id}-0` - Network 192.168.1.0/24
- `br-{router-id}-1` - Network 192.168.2.0/24

### QEMU Network Configuration

**Router:**
```bash
qemu-system-x86_64 \
  -netdev bridge,id=net0,br=br-router-0 \
  -device e1000,netdev=net0,mac=52:54:00:12:34:01 \
  -netdev bridge,id=net1,br=br-router-1 \
  -device e1000,netdev=net1,mac=52:54:00:12:34:02
```

**PC1 (connects to bridge 0):**
```bash
qemu-system-x86_64 \
  -netdev bridge,id=net0,br=br-router-0 \
  -device virtio-net-pci,netdev=net0
```

**PC2 (connects to bridge 1):**
```bash
qemu-system-x86_64 \
  -netdev bridge,id=net0,br=br-router-1 \
  -device virtio-net-pci,netdev=net0
```

### Prerequisites

1. **QEMU with bridge support**
2. **Linux bridge utilities** (`bridge-utils` package)
3. **Sudo access** for bridge management
4. **Base images:**
   - `router.qcow2` - Cisco router image
   - `ubuntu-pc.qcow2` - Linux PC image

---

## 🚨 Troubleshooting

### Common Issues

1. **Bridge Creation Fails**
   ```bash
   # Check if user has sudo access
   sudo -l
   
   # Manually create bridge
   sudo ip link add name test-br type bridge
   sudo ip link delete test-br
   ```

2. **VNC Connection Issues**
   ```bash
   # Check if ports are available
   netstat -tlnp | grep 591
   
   # Check QEMU processes
   ps aux | grep qemu
   ```

3. **Network Connectivity Issues**
   ```bash
   # Check bridge status
   ip link show type bridge
   
   # Check bridge interfaces
   bridge link show
   ```

4. **Router Not Responding**
   - Wait 2-3 minutes for full boot
   - Check VNC connection
   - Verify router image is valid

### Log Files

- **API Logs:** Check FastAPI console output
- **QEMU Logs:** Check system logs for QEMU errors
- **Network Logs:** `dmesg | grep bridge`

---

## 📚 Learning Objectives

After completing Task 2, you should understand:

1. **Network Segmentation** - How subnets isolate traffic
2. **Routing Fundamentals** - How routers connect different networks
3. **IP Configuration** - Static IP assignment and gateway configuration
4. **Network Testing** - Using ping to verify connectivity
5. **Virtualization Networking** - How virtual networks are implemented

---

## 🎓 Next Steps

1. **Extend the topology** - Add more PCs or networks
2. **Implement VLANs** - Create virtual LANs on the router
3. **Add routing protocols** - Configure OSPF or RIP
4. **Network security** - Add firewalls and ACLs
5. **Monitoring** - Implement network monitoring tools

**Happy networking! 🚀**