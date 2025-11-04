# Network Lab Fixes - Version 2 (TinyCore & Cisco IOS)

## Critical Issues Fixed

### 1. **Cisco IOS Router Configuration** ✅
**Problem**: Cisco IOS doesn't have a graphical interface - it's a text-based CLI router that runs headless.

**Solution**: 
- **Removed `-nographic`** flag (this conflicts with VNC)
- **Added `-serial mon:stdio`** to expose the Cisco IOS serial console
- Cisco IOS will now display its CLI through VNC, allowing Guacamole access
- VNC shows the router's serial console output where you can configure the router

**Technical Details**:
- Cisco IOS images run entirely through serial console
- The VNC connection shows the serial console output
- Users can interact with the router CLI through VNC/Guacamole
- Memory: 512M (sufficient for Cisco IOS router)
- Network: e1000 NICs (compatible with Cisco IOS)

### 2. **TinyCore Linux PCs** ✅
**Problem**: The code was configured for Ubuntu, but you're using TinyCore Linux (base.qcow2).

**Solution**:
- **Removed `-nographic`** flag (TinyCore has a graphical interface)
- **Reduced RAM to 256M** (TinyCore is ultra-lightweight, needs less RAM)
- **Changed to e1000 NIC** (better compatibility with TinyCore)
- **Updated network configuration commands** to use TinyCore's `ifconfig` syntax
- **Updated all references** from "Ubuntu" to "TinyCore Linux"

**Technical Details**:
- TinyCore Linux is a minimal Linux distribution (~30MB)
- Has a graphical desktop accessible via VNC
- Uses traditional `ifconfig` and `route` commands (not `ip` command)
- Memory: 256M (TinyCore runs well with minimal RAM)
- Network: e1000 NIC (better hardware compatibility)

### 3. **Network Configuration Commands** ✅
**Problem**: Ubuntu networking commands don't work on TinyCore Linux.

**Solution - Updated TinyCore Commands**:
```bash
# OLD (Ubuntu style):
sudo ip addr add 192.168.1.2/24 dev eth0
sudo ip link set eth0 up
sudo ip route add default via 192.168.1.1

# NEW (TinyCore style):
sudo ifconfig eth0 192.168.1.2 netmask 255.255.255.0
sudo route add default gw 192.168.1.1
```

### 4. **Base Image References** ✅
**Problem**: Code referenced `ubuntu-pc.qcow2` but you're using `base.qcow2`.

**Solution**:
- Updated `_prepare_device_images()` to use `base.qcow2` for TinyCore Linux
- Added clear error messages indicating which image files are missing
- Updated all documentation strings to mention TinyCore instead of Ubuntu

## Files Modified

### `/vms/network_lab.py`

#### Router Startup Changes:
```python
# Now uses serial console for Cisco IOS CLI access
"-serial", "mon:stdio",  # Exposes Cisco IOS console via VNC
# Removed: "-nographic"  # This conflicted with VNC
```

#### PC Startup Changes:
```python
# Optimized for TinyCore Linux
"-m", "256M",  # TinyCore needs less RAM (was 1G)
"-device", "e1000,netdev=net0",  # Better compatibility (was virtio-net-pci)
# Removed: "-nographic"  # TinyCore has graphical interface
```

#### Device Naming Changes:
- "Linux PC1" → "TinyCore PC1"
- "Linux PC2" → "TinyCore PC2"
- Description updated to mention TinyCore Linux

#### Configuration Script Changes:
- Network commands updated for TinyCore's `ifconfig`/`route` syntax
- Section renamed from "LINUX PC CONFIGURATION" to "TINYCORE LINUX PC CONFIGURATION"

## Expected Behavior After Fixes

### Cisco Router:
1. Starts in background with VNC access
2. Serial console visible through VNC/Guacamole
3. You'll see Cisco IOS boot messages and CLI prompt
4. Can configure interfaces using Cisco commands:
   ```
   enable
   configure terminal
   interface GigabitEthernet0/0
   ip address 192.168.1.1 255.255.255.0
   no shutdown
   ```

### TinyCore Linux PCs:
1. Starts with graphical desktop visible via VNC/Guacamole
2. Uses 256M RAM (efficient)
3. Network configuration with traditional Linux commands:
   ```bash
   sudo ifconfig eth0 192.168.1.2 netmask 255.255.255.0
   sudo route add default gw 192.168.1.1
   ```

## Testing Recommendations

### 1. Test Router Startup:
```bash
# Check if router process is running
ps aux | grep qemu | grep router

# Check VNC port is listening
lsof -i :5910  # or whatever VNC port assigned

# Access via Guacamole URL provided
```

### 2. Test PC Startup:
```bash
# Check if PC processes are running
ps aux | grep qemu | grep pc

# Check VNC ports
lsof -i :5911  # PC1
lsof -i :5912  # PC2
```

### 3. Test Networking:
1. Access router via Guacamole
2. Configure router interfaces with IPs
3. Access PC1 via Guacamole
4. Configure PC1 network
5. Ping from PC1 to router: `ping 192.168.1.1`
6. Repeat for PC2
7. Test inter-PC communication: PC1 ping PC2

## Key Differences: Cisco IOS vs TinyCore Linux

| Feature | Cisco IOS Router | TinyCore Linux PC |
|---------|------------------|-------------------|
| Interface | Serial console (text) | Graphical desktop |
| VNC Shows | CLI prompt | Desktop GUI |
| RAM | 512M | 256M |
| NIC Type | e1000 | e1000 |
| Config Method | Cisco CLI commands | Shell commands |
| `-nographic` | No (conflicts with VNC) | No (has GUI) |
| `-serial` | Yes (exposes console) | No (not needed) |

## Troubleshooting

### If Router Doesn't Show Console:
- Check if VNC port is accessible
- Try accessing through Guacamole URL
- Verify router.qcow2 is a valid Cisco IOS image
- Check QEMU process logs

### If TinyCore PCs Don't Boot:
- Verify base.qcow2 is valid TinyCore Linux image
- Check VNC connection through Guacamole
- Ensure sufficient permissions for QEMU
- Check if ports 5910-5912 are not blocked

### Network Issues:
- macOS users: User networking has limitations
- Linux users: Bridge networking may need sudo privileges
- Test connectivity to gateway first before inter-PC communication
- Ensure router interfaces are configured and in "up" state

## Integration Points

The network lab integrates with:
- **Backend (Guacamole)**: Provides VNC-to-web access
- **VMs (main.py)**: Orchestrates VM lifecycle
- **Frontend**: Displays topology and access URLs

All devices are accessible through Guacamole web interface at:
```
http://localhost:8080/guacamole
Login: guacadmin / guacadmin
```
