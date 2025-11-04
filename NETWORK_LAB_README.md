# Network Lab README - Complete Guide# Network Lab Integration - Task 2



## Current Status After FixesThis integration adds network lab functionality to your existing VM management system, specifically implementing **Task 2: Basic Routed Network** with a Cisco router and two Linux PCs.



### ✅ What's Working:## 🚀 Quick Start

- PC1 and PC2 boot successfully

- PCs are accessible via Guacamole### 1. Start the Backend Services



### ⚠️ What Was Fixed:```bash

- **Router QEMU Command**: Changed from `-serial mon:stdio` to `-nographic`# Start Guacamole (Docker)

  - `-serial mon:stdio` conflicts with `-daemonize`cd backend

  - `-nographic` properly redirects Cisco IOS console to VNCdocker-compose up -d

  

### 🔧 Network Configuration Issues# Start VM Manager API

cd ../vms

## Issue 1: Router Not Startingpython main.py

```

**Root Cause**: The `-serial mon:stdio` flag conflicts with `-daemonize` in QEMU, preventing the router from starting.

### 2. Start the Frontend

**Fix Applied**: Changed to `-nographic` which properly redirects the serial console to VNC.

```bash

**Verify Fix**:cd frontend

```bashnpm run dev

# After restarting the lab, check if router is running:```

ps aux | grep qemu | grep router

### 3. Test the Integration

# Should see something like:

# qemu-system-x86_64 -m 512M ... -nographic ... router-xxxxx.qcow2```bash

```# Test Guacamole integration

python test_guacamole_integration.py

## Issue 2: TinyCore Linux Network Configuration```



### Understanding TinyCore Networking### 4. Access the Application



TinyCore Linux does NOT auto-configure network on boot. You must manually configure it each time, or make it persistent.- **Frontend:** http://localhost:3000

- **API:** http://localhost:8000

### Step-by-Step Network Configuration- **Guacamole:** http://localhost:8080 (Login: guacadmin/guacadmin)



#### For PC1 (192.168.1.2):### 5. Create Your First Network Lab



1. **Access PC1 via Guacamole**1. Open the frontend at http://localhost:3000

2. Click the **"Network Labs"** button in the header

2. **Open Terminal** (usually right-click desktop → Terminal)3. Click **"Create Task 2 Lab"**

4. Start the lab and access devices via **Web** (Guacamole) or **VNC**

3. **Check network interfaces**:

   ```bash## 📋 What's Included

   ifconfig -a

   ```### Backend Extensions

   You should see `eth0` or similar.

- **`network_lab.py`** - Cross-platform network lab management system

4. **Configure IP address**:- **Guacamole Integration** - Automatic web-based device access

   ```bash- **Extended API endpoints** in `main.py`:

   sudo ifconfig eth0 192.168.1.2 netmask 255.255.255.0 up  - `POST /api/labs/task2` - Create Task 2 lab

   ```  - `GET /api/labs` - List all labs

  - `GET /api/labs/{id}` - Get lab details

5. **Add default gateway**:  - `POST /api/labs/{id}/start` - Start lab

   ```bash  - `POST /api/labs/{id}/stop` - Stop lab

   sudo route add default gw 192.168.1.1  - `DELETE /api/labs/{id}` - Delete lab

   ```  - `GET /api/labs/{id}/config` - Get configuration script



6. **Verify configuration**:### Frontend Extensions

   ```bash

   ifconfig eth0- **`NetworkLab.tsx`** - Complete network lab management UI with dual access

   route -n- **`network-lab-service.ts`** - API service with Guacamole support

   ```- **Dual Access Buttons** - Both VNC and Web (Guacamole) access

   

   Expected output:### Cross-Platform Support

   ```

   eth0      Link encap:Ethernet  HWaddr XX:XX:XX:XX:XX:XX- **macOS** - User networking mode (simplified but functional)

             inet addr:192.168.1.2  Bcast:192.168.1.255  Mask:255.255.255.0- **Linux** - Full bridge networking with isolation

             UP BROADCAST RUNNING MULTICAST  MTU:1500  Metric:1- **Automatic Detection** - System type detected and configured automatically

   

   Kernel IP routing table### Network Images

   Destination     Gateway         Genmask         Flags Metric Ref    Use Iface

   0.0.0.0         192.168.1.1     0.0.0.0         UG    0      0        0 eth0- **`router.qcow2`** - Cisco router image (122MB)

   192.168.1.0     0.0.0.0         255.255.255.0   U     0      0        0 eth0- **`ubuntu-pc.qcow2`** - Linux PC image (289MB)

   ```

### Utilities

7. **Test connectivity to router**:

   ```bash- **`setup_bridges.sh`** - Network bridge management script (Linux)

   ping -c 4 192.168.1.1- **`test_network_lab.py`** - API testing script

   ```- **`test_guacamole_integration.py`** - Guacamole integration test

- **Documentation** - Complete API and configuration docs

#### For PC2 (192.168.2.2):

## 🌐 Task 2 Network Topology

Same steps but with different IP:

```bash```

sudo ifconfig eth0 192.168.2.2 netmask 255.255.255.0 upPC1 (192.168.1.2) ──── [GigE0/0] Router [GigE0/1] ──── PC2 (192.168.2.2)

sudo route add default gw 192.168.2.1                         192.168.1.1    192.168.2.1

ping -c 4 192.168.2.1                         

```Network 1: 192.168.1.0/24          Network 2: 192.168.2.0/24

```

### Making TinyCore Network Config Persistent

### Device Configuration

TinyCore uses `/opt/bootlocal.sh` for startup scripts:

| Device | Interface | IP Address | Subnet Mask | Network |

```bash|--------|-----------|------------|-------------|---------|

# Edit bootlocal.sh| Router | GigabitEthernet0/0 | 192.168.1.1 | 255.255.255.0 | 192.168.1.0/24 |

sudo nano /opt/bootlocal.sh| Router | GigabitEthernet0/1 | 192.168.2.1 | 255.255.255.0 | 192.168.2.0/24 |

| Linux PC1 | eth0 | 192.168.1.2 | 255.255.255.0 | 192.168.1.0/24 |

# Add these lines (for PC1):| Linux PC2 | eth0 | 192.168.2.2 | 255.255.255.0 | 192.168.2.0/24 |

ifconfig eth0 192.168.1.2 netmask 255.255.255.0 up

route add default gw 192.168.1.1## 🛠️ Configuration Steps



# Save file (Ctrl+O, Enter, Ctrl+X)### 1. Router Configuration (Cisco IOS)



# Backup configurationAccess router via VNC and run:

filetool.sh -b

``````cisco

enable

This will auto-configure network on next boot.configure terminal



## Issue 3: Cisco Router Configurationinterface GigabitEthernet0/0

ip address 192.168.1.1 255.255.255.0

### Accessing the Routerno shutdown

exit

1. **Via Guacamole**: Use the router's Guacamole URL

2. **Via VNC Client**: Connect to the VNC port (e.g., 5910)interface GigabitEthernet0/1

ip address 192.168.2.1 255.255.255.0

### What You Should Seeno shutdown

exit

When you access the router via VNC/Guacamole, you should see:

- Boot messages scrollingip routing

- Eventually: `Router>` prompt or `Router#` promptwrite memory

```

### If Router Console is Blank

### 2. PC Configuration

Try pressing **Enter** or **Space** several times. Cisco IOS might be waiting for input.

**PC1:**

### Basic Router Configuration```bash

sudo ip addr add 192.168.1.2/24 dev eth0

```ciscosudo ip link set eth0 up

# Enter privileged modesudo ip route add default via 192.168.1.1

enable```



# Enter configuration mode**PC2:**

configure terminal```bash

sudo ip addr add 192.168.2.2/24 dev eth0

# Configure first interface (connects to PC1)sudo ip link set eth0 up

interface GigabitEthernet0/0sudo ip route add default via 192.168.2.1

 ip address 192.168.1.1 255.255.255.0```

 no shutdown

 exit### 3. Test Connectivity



# Configure second interface (connects to PC2)From PC1:

interface GigabitEthernet0/1```bash

 ip address 192.168.2.1 255.255.255.0ping 192.168.1.1    # Router gateway

 no shutdownping 192.168.2.2    # PC2 (should work after routing)

 exit```



# Enable IP routing (should be on by default)From PC2:

ip routing```bash

ping 192.168.2.1    # Router gateway  

# Exit and saveping 192.168.1.2    # PC1 (should work after routing)

end```

write memory

```## 🧪 Testing



### Verify Router Configuration### Automated Testing



```cisco```bash

# Check interface status# Test the API endpoints

show ip interface briefpython test_network_lab.py

```

# Should show:

# Interface              IP-Address      OK? Method Status                Protocol### Manual Testing

# GigabitEthernet0/0     192.168.1.1     YES manual up                    up

# GigabitEthernet0/1     192.168.2.1     YES manual up                    up1. **Create Lab:** Use frontend or API

2. **Start Lab:** All devices boot automatically

# Check routing table3. **Configure Devices:** Use VNC to access and configure

show ip route4. **Test Connectivity:** Ping between devices

5. **Stop/Delete Lab:** Clean up resources

# Should show directly connected routes:

# C    192.168.1.0/24 is directly connected, GigabitEthernet0/0## 🔧 System Requirements

# C    192.168.2.0/24 is directly connected, GigabitEthernet0/1

```### Software Dependencies



## Issue 4: macOS User Networking Limitations- **Python 3.8+** with FastAPI, asyncio

- **QEMU** with bridge networking support

### Understanding the Limitation- **Docker & Docker Compose** for Guacamole

- **Linux bridge utilities** (`bridge-utils`)

On macOS, the lab uses QEMU's "user networking" mode, which has limitations:- **Node.js 18+** for frontend

- VMs can't directly communicate with each other via their assigned IPs- **Sudo access** for bridge management

- Each VM gets its own NAT network from QEMU

- VMs can reach the host and internet, but not each other### Hardware Requirements



### Testing What Works- **RAM:** 4GB+ (each VM uses 512MB-2GB)

- **Storage:** 2GB+ for VM images

#### ✅ These Will Work:- **CPU:** Multi-core recommended

```bash- **Network:** Bridge networking capability

# From PC1 or PC2 - ping host (macOS)

ping -c 4 10.0.2.2  # QEMU default gateway## 🚨 Troubleshooting



# From PC1 or PC2 - ping internet### Common Issues

ping -c 4 8.8.8.8

ping -c 4 google.com1. **Bridge Creation Fails**

```   ```bash

   # Check sudo access

#### ❌ These WON'T Work (on macOS):   sudo -l

```bash   

# From PC1 - ping router   # Test bridge creation

ping 192.168.1.1  # Won't work with user networking   sudo ip link add name test-br type bridge

   sudo ip link delete test-br

# From PC1 - ping PC2   ```

ping 192.168.2.2  # Won't work with user networking

```2. **VNC Connection Issues**

   ```bash

### Solution for macOS Users   # Check port availability

   netstat -tlnp | grep 591

**Option 1**: Use Linux host with bridge networking (requires sudo)   

   # Check QEMU processes

**Option 2**: Use socket networking for inter-VM communication (advanced)   ps aux | grep qemu

   ```

**Option 3**: Accept limitation and test router/PC configuration individually

3. **API Connection Issues**

## Complete Testing Procedure   ```bash

   # Test API health

### Step 1: Verify All VMs Running   curl http://localhost:8000/health

```bash   

ps aux | grep qemu | grep -v grep   # Check if service is running

# Should see 3 processes: router, pc1, pc2   ps aux | grep python

```   ```



### Step 2: Test Router Access### Network Bridge Management

1. Access router via Guacamole

2. Press Enter to see prompt```bash

3. Type `show version` to verify it's working# Setup bridges (if needed)

./vms/setup_bridges.sh setup

### Step 3: Configure Router

Follow router configuration above# Check bridge status

./vms/setup_bridges.sh status

### Step 4: Configure PC1

Follow PC1 configuration above# Cleanup bridges

./vms/setup_bridges.sh cleanup

### Step 5: Configure PC2```

Follow PC2 configuration above

## 📚 Documentation

### Step 6: Test Connectivity

- **`vms/NETWORK_LAB_DOCUMENTATION.md`** - Complete API documentation

#### On macOS (User Networking):- **`vms/API_DOCUMENTATION.md`** - Original VM API docs

```bash- **Frontend components** - Inline documentation

# From each PC, test internet

ping -c 4 8.8.8.8## 🎯 Learning Objectives



# From each PC, test DNSAfter completing this integration, you'll understand:

ping -c 4 google.com

```1. **Network Virtualization** - How virtual networks are created and managed

2. **API Design** - RESTful APIs for complex resource management

#### On Linux (Bridge Networking):3. **Frontend Integration** - React components for network management

```bash4. **QEMU Networking** - Bridge networking and device configuration

# From PC15. **Network Routing** - Basic routing between subnets

ping -c 4 192.168.1.1   # Router interface

ping -c 4 192.168.2.1   # Router other interface## 🚀 Next Steps

ping -c 4 192.168.2.2   # PC2

### Extend the System

# From PC2

ping -c 4 192.168.2.1   # Router interface1. **Add More Topologies** - Create different network scenarios

ping -c 4 192.168.1.1   # Router other interface2. **VLAN Support** - Implement virtual LANs

ping -c 4 192.168.1.2   # PC13. **Monitoring** - Add network monitoring and visualization

```4. **Automation** - Auto-configure devices on startup

5. **Security** - Add firewall and ACL configuration

## Troubleshooting Commands

### Integration Ideas

### Check VM Status

```bash1. **Save/Load Topologies** - Persist network configurations

# List all QEMU processes2. **Template System** - Create reusable network templates

ps aux | grep qemu | grep -v grep3. **Real-time Monitoring** - Live network status updates

4. **Collaboration** - Multi-user lab sharing

# Check specific VM5. **Assessment** - Automated connectivity testing

ps aux | grep qemu | grep router

ps aux | grep qemu | grep pc1## 🎉 Success!

ps aux | grep qemu | grep pc2

```You now have a fully integrated network lab system that can:



### Check VNC Ports- ✅ Create complex network topologies

```bash- ✅ Manage multiple VMs with proper networking

# Check if VNC ports are listening- ✅ Provide web-based access via Guacamole

lsof -i :5910  # Router- ✅ Generate configuration scripts

lsof -i :5911  # PC1- ✅ Test network connectivity

lsof -i :5912  # PC2- ✅ Clean up resources automatically

```

**Happy networking! 🌐**
### Check Guacamole
```bash
# Check Guacamole container
docker ps | grep guacamole

# Check Guacamole logs
docker logs <container_id>
```

### Test VNC Directly
```bash
# Use a VNC client (like RealVNC or TigerVNC)
# Connect to: localhost:5910 (router)
#            localhost:5911 (PC1)
#            localhost:5912 (PC2)
```

## Common Issues and Solutions

### Issue: "Router not showing in Guacamole"
**Solution**: 
1. Stop the lab
2. Restart the lab (router will now use `-nographic` flag)
3. Wait 10-15 seconds for router to boot
4. Access via Guacamole URL

### Issue: "TinyCore network not configured"
**Solution**: Follow the manual configuration steps above. TinyCore doesn't auto-configure.

### Issue: "Can't ping between VMs on macOS"
**Solution**: This is expected with user networking. Use Linux with bridge networking for full connectivity.

### Issue: "Router console blank"
**Solution**: 
1. Press Enter several times
2. Wait for router to fully boot (can take 30-60 seconds)
3. Try typing `?` to see if router responds

### Issue: "eth0 not found in TinyCore"
**Solution**: 
1. Run `ifconfig -a` to see all interfaces
2. The interface might be named differently (eth1, ens3, etc.)
3. Use the actual interface name in configuration commands

## Quick Reference

### TinyCore Network Setup (PC1)
```bash
sudo ifconfig eth0 192.168.1.2 netmask 255.255.255.0 up
sudo route add default gw 192.168.1.1
```

### TinyCore Network Setup (PC2)
```bash
sudo ifconfig eth0 192.168.2.2 netmask 255.255.255.0 up
sudo route add default gw 192.168.2.1
```

### Cisco Router Setup
```cisco
enable
configure terminal
interface GigabitEthernet0/0
 ip address 192.168.1.1 255.255.255.0
 no shutdown
interface GigabitEthernet0/1
 ip address 192.168.2.1 255.255.255.0
 no shutdown
end
write memory
```

### Verify Everything
```bash
# On router:
show ip interface brief
show ip route

# On PCs:
ifconfig eth0
route -n
ping -c 4 <gateway>
```
