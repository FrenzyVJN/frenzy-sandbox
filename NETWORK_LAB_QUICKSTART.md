# Quick Start Guide - Network Lab

## Overview
Network lab with 1 Cisco IOS Router + 2 TinyCore Linux PCs

## Network Topology
```
PC1 (192.168.1.2) ←→ [Router GigE0/0 (192.168.1.1)]
                      [Router GigE0/1 (192.168.2.1)] ←→ PC2 (192.168.2.2)
```

## Required Images
- `router.qcow2` - Cisco IOS router image
- `base.qcow2` - TinyCore Linux image

## How to Use

### 1. Start the Lab
```bash
# Via FastAPI endpoint
POST /api/network-labs/task2
```

This will:
- Create 3 VMs (1 router + 2 PCs)
- Assign VNC ports (starting from 5910)
- Generate Guacamole URLs
- Start QEMU processes

### 2. Access Devices

#### Via Guacamole Web Interface:
```
URL: http://localhost:8080/guacamole
Login: guacadmin / guacadmin
```

#### Direct VNC Access:
- Router: Port 5910
- PC1: Port 5911
- PC2: Port 5912

### 3. Configure Cisco Router

Access router via VNC/Guacamole, you'll see Cisco IOS CLI:

```cisco
enable
configure terminal

! Configure interface for Network 1
interface GigabitEthernet0/0
ip address 192.168.1.1 255.255.255.0
no shutdown
exit

! Configure interface for Network 2
interface GigabitEthernet0/1
ip address 192.168.2.1 255.255.255.0
no shutdown
exit

! Enable routing
ip routing

! Save configuration
write memory
exit
```

### 4. Configure TinyCore PC1

Access PC1 via VNC/Guacamole, open terminal:

```bash
# Configure network interface
sudo ifconfig eth0 192.168.1.2 netmask 255.255.255.0

# Add default gateway
sudo route add default gw 192.168.1.1

# Test connectivity
ping -c 4 192.168.1.1  # Ping router
```

### 5. Configure TinyCore PC2

Access PC2 via VNC/Guacamole, open terminal:

```bash
# Configure network interface
sudo ifconfig eth0 192.168.2.2 netmask 255.255.255.0

# Add default gateway
sudo route add default gw 192.168.2.1

# Test connectivity
ping -c 4 192.168.2.1  # Ping router
```

### 6. Test Inter-PC Communication

From PC1:
```bash
ping -c 4 192.168.2.1  # Ping router's other interface
ping -c 4 192.168.2.2  # Ping PC2
```

From PC2:
```bash
ping -c 4 192.168.1.1  # Ping router's other interface
ping -c 4 192.168.1.2  # Ping PC1
```

## Troubleshooting

### Router Not Responding
```bash
# Check if QEMU process is running
ps aux | grep qemu | grep router

# Check VNC port
lsof -i :5910

# Restart router via API
POST /api/network-labs/{lab_id}/devices/{device_id}/restart
```

### PC Not Booting
```bash
# Check QEMU process
ps aux | grep qemu | grep pc1

# Check VNC port
lsof -i :5911

# Verify image exists
ls -lh base.qcow2
```

### Network Not Working

1. **Check Router Configuration**:
   ```cisco
   show ip interface brief
   show ip route
   ```

2. **Check PC Configuration**:
   ```bash
   ifconfig eth0
   route -n
   ```

3. **Check Connectivity**:
   ```bash
   # From PC, ping gateway first
   ping -c 4 192.168.1.1
   
   # Then try other network
   ping -c 4 192.168.2.1
   ```

### Guacamole URLs Not Working

Check:
1. Guacamole is running: `docker ps | grep guacamole`
2. VNC ports are accessible: `lsof -i :5910-5912`
3. Token is valid in URL
4. Try accessing directly via VNC client

## API Endpoints

### Create Lab
```bash
POST /api/network-labs/task2
Response: {lab_id, devices, networks, status}
```

### Start Lab
```bash
POST /api/network-labs/{lab_id}/start
Response: {lab details with guacamole_urls}
```

### Stop Lab
```bash
POST /api/network-labs/{lab_id}/stop
Response: {status: "stopped"}
```

### Get Lab Info
```bash
GET /api/network-labs/{lab_id}
Response: {lab details, device status, URLs}
```

### Get Configuration Script
```bash
GET /api/network-labs/{lab_id}/config
Response: {configuration commands and instructions}
```

### Delete Lab
```bash
DELETE /api/network-labs/{lab_id}
Response: {message: "Lab deleted"}
```

## Common Commands

### Cisco IOS Router
```cisco
! View interfaces
show ip interface brief

! View routing table
show ip route

! View running config
show running-config

! Save config
write memory

! Reboot
reload
```

### TinyCore Linux
```bash
# View network config
ifconfig
route -n

# Test connectivity
ping -c 4 <ip>

# View processes
ps aux

# Reboot
sudo reboot
```

## Performance Tips

1. **Memory Usage**:
   - Router: 512M (sufficient)
   - PCs: 256M each (TinyCore is lightweight)

2. **CPU Usage**:
   - All VMs use 1 vCPU
   - Total: ~3 vCPUs

3. **Disk Usage**:
   - Router: ~128MB
   - PC: ~34MB each
   - Total: ~196MB per lab instance

4. **Network Performance**:
   - User networking: Good for testing
   - Bridge networking: Better isolation (Linux only)

## Notes

- **macOS Users**: User networking mode (limited inter-VM communication)
- **Linux Users**: Bridge networking available (requires sudo)
- **Cisco IOS**: Accessed via serial console through VNC
- **TinyCore**: Has graphical desktop accessible via VNC
- All devices accessible through Guacamole web interface
