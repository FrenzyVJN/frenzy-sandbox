import asyncio
import shutil
import uuid
import os
import signal
import subprocess
import time
import json
import platform
import requests
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from fastapi import HTTPException
from url_fix import encode_guac_client_id

@dataclass
class NetworkInterface:
    name: str
    ip_address: str
    subnet_mask: str
    network: str

@dataclass
class NetworkDevice:
    id: str
    name: str
    device_type: str  # 'router', 'pc'
    image_path: str
    interfaces: List[NetworkInterface]
    vnc_port: int
    process_pid: Optional[int] = None
    status: str = "stopped"
    guacamole_url: Optional[str] = None

@dataclass
class NetworkLab:
    id: str
    name: str
    description: str
    devices: List[NetworkDevice]
    networks: List[str]
    status: str = "stopped"
    created_at: str = ""

class NetworkLabManager:
    def __init__(self):
        self.labs: Dict[str, NetworkLab] = {}
        self.next_vnc_port = 5910  # Start higher to avoid conflicts
        self.system_type = platform.system().lower()  # 'darwin' for Mac, 'linux' for Linux
        
        # Guacamole Configuration
        self.guacamole_url = "http://localhost:8080"
        self.guacamole_username = "guacadmin"
        self.guacamole_password = "guacadmin"
        
    def get_next_available_port(self) -> int:
        port = self.next_vnc_port
        self.next_vnc_port += 1
        return port
    
    async def create_guacamole_connection(self, device: NetworkDevice) -> Optional[str]:
        """Create Guacamole connection for network device"""
        try:
            # Authenticate with Guacamole
            auth_data = {"username": self.guacamole_username, "password": self.guacamole_password}
            auth_response = requests.post(
                f"{self.guacamole_url}/guacamole/api/tokens", 
                data=auth_data, 
                timeout=10
            )
            
            if auth_response.status_code != 200:
                print(f"Guacamole auth failed: {auth_response.status_code}")
                return None
                
            token = auth_response.json().get("authToken")
            
            # Create connection
            connection_data = {
                "name": f"NetLab-{device.name}-{device.id[:8]}",
                "protocol": "vnc",
                "parameters": {
                    "hostname": "host.docker.internal" if self.system_type == "darwin" else "host.docker.internal",
                    "port": str(device.vnc_port),
                    "password": "",
                    "color-depth": "24",
                    "cursor": "remote",
                    "autoretry": "5",
                },
                "attributes": {
                    "max-connections": "2",
                    "max-connections-per-user": "10"
                },
            }
            
            headers = {"Content-Type": "application/json", "Guacamole-Token": token}
            create_response = requests.post(
                f"{self.guacamole_url}/guacamole/api/session/data/mysql/connections",
                json=connection_data,
                headers=headers,
                timeout=10,
            )
            
            if create_response.status_code == 200:
                connection_id = create_response.json().get("identifier")
                encoded_id = encode_guac_client_id(int(connection_id), "mysql")
                guac_url = f"{self.guacamole_url}/guacamole/#/client/{encoded_id}?token={token}"
                print(f"Created Guacamole connection for {device.name}: {guac_url}")
                return guac_url
            else:
                print(f"Failed to create Guacamole connection: {create_response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error creating Guacamole connection for {device.name}: {e}")
            return None
    
    async def delete_guacamole_connection(self, device: NetworkDevice) -> bool:
        """Delete Guacamole connection for network device"""
        try:
            # Authenticate with Guacamole
            auth_data = {"username": self.guacamole_username, "password": self.guacamole_password}
            auth_response = requests.post(
                f"{self.guacamole_url}/guacamole/api/tokens", 
                data=auth_data, 
                timeout=10
            )
            
            if auth_response.status_code != 200:
                return False
                
            token = auth_response.json().get("authToken")
            headers = {"Guacamole-Token": token}
            
            # Get all connections
            connections_response = requests.get(
                f"{self.guacamole_url}/guacamole/api/session/data/mysql/connections",
                headers=headers,
                timeout=10,
            )
            
            if connections_response.status_code == 200:
                connections = connections_response.json()
                connection_name = f"NetLab-{device.name}-{device.id[:8]}"
                
                for conn_id, conn_data in connections.items():
                    if conn_data.get("name") == connection_name:
                        delete_response = requests.delete(
                            f"{self.guacamole_url}/guacamole/api/session/data/mysql/connections/{conn_id}",
                            headers=headers,
                            timeout=10,
                        )
                        return delete_response.status_code == 204
            return False
            
        except Exception as e:
            print(f"Error deleting Guacamole connection for {device.name}: {e}")
            return False
    
    def find_qemu_process_by_disk_image(self, disk_image_name: str) -> Optional[int]:
        try:
            result = subprocess.run(
                ["ps", "-eo", "pid,command"],
                capture_output=True,
                text=True,
                check=True
            )
            lines = result.stdout.strip().split('\n')[1:]
            for line in lines:
                if 'qemu-system' in line and disk_image_name in line:
                    pid_str = line.strip().split()[0]
                    try:
                        return int(pid_str)
                    except ValueError:
                        continue
            return None
        except Exception as e:
            print(f"Error finding QEMU process: {e}")
            return None

    def kill_qemu_process(self, device_id: str, disk_image_name: str) -> bool:
        try:
            pid = self.find_qemu_process_by_disk_image(disk_image_name)
            if pid:
                print(f"Found QEMU process PID {pid} for device {device_id}")
                os.kill(pid, signal.SIGTERM)
                time.sleep(1)
                try:
                    os.kill(pid, 0)
                    print(f"Process {pid} still running, sending SIGKILL")
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    print(f"Process {pid} terminated successfully")
                return True
            else:
                print(f"Could not find QEMU process for device {device_id}")
                return False
        except ProcessLookupError:
            return True
        except Exception as e:
            print(f"Error killing QEMU process for device {device_id}: {e}")
            return False

    async def create_task2_lab(self) -> NetworkLab:
        """Create the specific Task 2 network lab topology"""
        lab_id = str(uuid.uuid4())
        
        # Define the network topology for Task 2
        router_interfaces = [
            NetworkInterface(
                name="GigabitEthernet0/0",
                ip_address="192.168.1.1",
                subnet_mask="255.255.255.0",
                network="192.168.1.0/24"
            ),
            NetworkInterface(
                name="GigabitEthernet0/1", 
                ip_address="192.168.2.1",
                subnet_mask="255.255.255.0",
                network="192.168.2.0/24"
            )
        ]
        
        pc1_interfaces = [
            NetworkInterface(
                name="eth0",
                ip_address="192.168.1.2",
                subnet_mask="255.255.255.0", 
                network="192.168.1.0/24"
            )
        ]
        
        pc2_interfaces = [
            NetworkInterface(
                name="eth0",
                ip_address="192.168.2.2",
                subnet_mask="255.255.255.0",
                network="192.168.2.0/24"
            )
        ]
        
        # Create devices
        router = NetworkDevice(
            id=f"router-{lab_id[:8]}",
            name="Cisco Router",
            device_type="router",
            image_path=f"router-{lab_id[:8]}.qcow2",
            interfaces=router_interfaces,
            vnc_port=self.get_next_available_port()
        )
        
        pc1 = NetworkDevice(
            id=f"pc1-{lab_id[:8]}",
            name="TinyCore PC1",
            device_type="pc",
            image_path=f"pc1-{lab_id[:8]}.qcow2",
            interfaces=pc1_interfaces,
            vnc_port=self.get_next_available_port()
        )
        
        pc2 = NetworkDevice(
            id=f"pc2-{lab_id[:8]}",
            name="TinyCore PC2", 
            device_type="pc",
            image_path=f"pc2-{lab_id[:8]}.qcow2",
            interfaces=pc2_interfaces,
            vnc_port=self.get_next_available_port()
        )
        
        lab = NetworkLab(
            id=lab_id,
            name="Task 2 - Basic Routed Network",
            description="Cisco Router with two TinyCore Linux PCs in different subnets",
            devices=[router, pc1, pc2],
            networks=["192.168.1.0/24", "192.168.2.0/24"],
            created_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        
        # Copy base images for each device
        await self._prepare_device_images(lab)
        
        self.labs[lab_id] = lab
        return lab
    
    async def _prepare_device_images(self, lab: NetworkLab):
        """Copy base images for lab devices (router.qcow2 and base.qcow2 TinyCore)"""
        base_router_path = Path("router.qcow2")
        base_pc_path = Path("base.qcow2")  # TinyCore Linux
        
        if not base_router_path.exists():
            raise HTTPException(status_code=500, detail="Router base image (router.qcow2) not found")
        if not base_pc_path.exists():
            raise HTTPException(status_code=500, detail="TinyCore PC base image (base.qcow2) not found")
            
        for device in lab.devices:
            if device.device_type == "router":
                shutil.copy(base_router_path, device.image_path)
            elif device.device_type == "pc":
                shutil.copy(base_pc_path, device.image_path)
    
    async def start_lab(self, lab_id: str) -> NetworkLab:
        """Start all devices in a network lab"""
        if lab_id not in self.labs:
            raise HTTPException(status_code=404, detail="Lab not found")
            
        lab = self.labs[lab_id]
        
        # Start devices in order: router first, then PCs
        for device in lab.devices:
            await self._start_device(device, lab)
        
        # Display macOS networking warning
        if self.system_type == "darwin":
            print("\n" + "="*70)
            print("⚠️  macOS NETWORKING LIMITATION WARNING")
            print("="*70)
            print("You are running on macOS with QEMU user networking mode.")
            print("VMs CANNOT communicate with each other using assigned IPs.")
            print("")
            print("❌ Won't work: PC1 → Router → PC2 communication")
            print("✅ Will work: Each VM can access host and internet")
            print("")
            print("For full network simulation, use Linux with bridge networking.")
            print("="*70 + "\n")
            
        lab.status = "running"
        return lab
    
    async def _start_device(self, device: NetworkDevice, lab: NetworkLab):
        """Start a single device with proper network configuration"""
        if device.device_type == "router":
            await self._start_router(device)
        elif device.device_type == "pc":
            await self._start_pc(device, lab)
    
    async def _start_router(self, device: NetworkDevice):
        """Start Cisco router with network interfaces - VNC access to serial console"""
        vnc_display = device.vnc_port - 5900
        
        # Create network bridges for the router interfaces
        await self._create_network_bridges(device)
        
        # Cisco IOS routers use serial console (no GUI)
        # We use -nographic to redirect console to VNC
        # The VNC display will show the Cisco IOS CLI
        
        # Build QEMU command based on system type
        if self.system_type == "darwin":  # macOS - use user networking
            command = [
                "qemu-system-x86_64",
                "-m", "512M",
                "-smp", "1", 
                "-hda", device.image_path,
                "-vnc", f"0.0.0.0:{vnc_display}",
                "-nographic",  # Redirect serial console to VNC for Cisco IOS
                # Use user networking on macOS (simpler but less isolated)
                "-netdev", "user,id=net0",
                "-device", "e1000,netdev=net0,mac=52:54:00:12:34:01",
                "-netdev", "user,id=net1", 
                "-device", "e1000,netdev=net1,mac=52:54:00:12:34:02",
                "-daemonize"
            ]
        else:  # Linux - try bridge networking, fallback to user
            try:
                command = [
                    "qemu-system-x86_64",
                    "-m", "512M",
                    "-smp", "1", 
                    "-hda", device.image_path,
                    "-vnc", f"0.0.0.0:{vnc_display}",
                    "-nographic",  # Redirect serial console to VNC for Cisco IOS
                    # First interface (GigE0/0) - Network 192.168.1.0/24
                    "-netdev", f"bridge,id=net0,br=br-{device.id}-0",
                    "-device", "e1000,netdev=net0,mac=52:54:00:12:34:01",
                    # Second interface (GigE0/1) - Network 192.168.2.0/24  
                    "-netdev", f"bridge,id=net1,br=br-{device.id}-1",
                    "-device", "e1000,netdev=net1,mac=52:54:00:12:34:02",
                    "-daemonize"
                ]
            except Exception:
                # Fallback to user networking
                command = [
                    "qemu-system-x86_64",
                    "-m", "512M",
                    "-smp", "1", 
                    "-hda", device.image_path,
                    "-vnc", f"0.0.0.0:{vnc_display}",
                    "-nographic",  # Redirect serial console to VNC for Cisco IOS
                    "-netdev", "user,id=net0",
                    "-device", "e1000,netdev=net0,mac=52:54:00:12:34:01",
                    "-netdev", "user,id=net1",
                    "-device", "e1000,netdev=net1,mac=52:54:00:12:34:02",
                    "-daemonize"
                ]
        
        process = await asyncio.create_subprocess_exec(
            *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        await asyncio.sleep(3)  # Give router more time to boot
        
        device.process_pid = self.find_qemu_process_by_disk_image(device.image_path)
        device.status = "running"
        
        # Create Guacamole connection
        device.guacamole_url = await self.create_guacamole_connection(device)
    
    async def _start_pc(self, device: NetworkDevice, lab: NetworkLab):
        """Start TinyCore Linux PC connected to appropriate network"""
        vnc_display = device.vnc_port - 5900
        
        # TinyCore Linux is a minimal distribution that works well with VNC
        # We keep VNC enabled for graphical access via Guacamole
        
        # Build QEMU command based on system type
        if self.system_type == "darwin":  # macOS - use user networking
            command = [
                "qemu-system-x86_64",
                "-m", "256M",  # TinyCore needs less RAM
                "-smp", "1",
                "-hda", device.image_path,
                "-vnc", f"0.0.0.0:{vnc_display}",
                # TinyCore Linux with graphical access via VNC
                "-netdev", "user,id=net0",
                "-device", "e1000,netdev=net0",  # e1000 has better compatibility
                "-daemonize"
            ]
        else:  # Linux - try bridge networking, fallback to user
            try:
                # Determine which bridge to connect to based on IP
                router = next(d for d in lab.devices if d.device_type == "router")
                if device.interfaces[0].ip_address.startswith("192.168.1"):
                    bridge_name = f"br-{router.id}-0"
                elif device.interfaces[0].ip_address.startswith("192.168.2"):
                    bridge_name = f"br-{router.id}-1"
                else:
                    bridge_name = f"br-{router.id}-0"  # Default
                
                command = [
                    "qemu-system-x86_64",
                    "-m", "256M",  # TinyCore needs less RAM
                    "-smp", "1",
                    "-hda", device.image_path,
                    "-vnc", f"0.0.0.0:{vnc_display}",
                    # TinyCore Linux with graphical access via VNC
                    "-netdev", f"bridge,id=net0,br={bridge_name}",
                    "-device", "e1000,netdev=net0",  # e1000 has better compatibility
                    "-daemonize"
                ]
            except Exception:
                # Fallback to user networking
                command = [
                    "qemu-system-x86_64",
                    "-m", "256M",  # TinyCore needs less RAM
                    "-smp", "1",
                    "-hda", device.image_path,
                    "-vnc", f"0.0.0.0:{vnc_display}",
                    # TinyCore Linux with graphical access via VNC
                    "-netdev", "user,id=net0",
                    "-device", "e1000,netdev=net0",  # e1000 has better compatibility
                    "-daemonize"
                ]
        
        process = await asyncio.create_subprocess_exec(
            *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        await asyncio.sleep(2)
        
        device.process_pid = self.find_qemu_process_by_disk_image(device.image_path)
        device.status = "running"
        
        # Create Guacamole connection
        device.guacamole_url = await self.create_guacamole_connection(device)
    
    async def _create_network_bridges(self, router_device: NetworkDevice):
        """Create network bridges for router interfaces (Linux/Mac compatible)"""
        try:
            for i, interface in enumerate(router_device.interfaces):
                bridge_name = f"br-{router_device.id}-{i}"
                
                if self.system_type == "darwin":  # macOS
                    # On macOS, we'll use user networking instead of bridges
                    # This is a limitation but provides better compatibility
                    print(f"macOS detected: Using user networking for {interface.name}")
                    print(f"Bridge {bridge_name} simulated (user networking)")
                    
                elif self.system_type == "linux":  # Linux
                    try:
                        # Create bridge
                        result = subprocess.run([
                            "sudo", "ip", "link", "add", "name", bridge_name, "type", "bridge"
                        ], capture_output=True, text=True)
                        
                        if result.returncode != 0 and "File exists" not in result.stderr:
                            print(f"Warning: Could not create bridge {bridge_name}: {result.stderr}")
                        
                        # Bring bridge up
                        subprocess.run([
                            "sudo", "ip", "link", "set", "dev", bridge_name, "up"
                        ], check=False)
                        
                        print(f"Created bridge {bridge_name} for {interface.name}")
                        
                    except Exception as bridge_error:
                        print(f"Bridge creation failed, falling back to user networking: {bridge_error}")
                        
                else:
                    print(f"Unknown system type {self.system_type}, using user networking")
                
        except Exception as e:
            print(f"Error in bridge setup: {e}")
            print("Continuing with user networking fallback")
    
    async def stop_lab(self, lab_id: str) -> NetworkLab:
        """Stop all devices in a network lab"""
        if lab_id not in self.labs:
            raise HTTPException(status_code=404, detail="Lab not found")
            
        lab = self.labs[lab_id]
        
        for device in lab.devices:
            if device.process_pid:
                self.kill_qemu_process(device.id, device.image_path)
                device.process_pid = None
                device.status = "stopped"
                
            # Clean up Guacamole connection
            if device.guacamole_url:
                await self.delete_guacamole_connection(device)
                device.guacamole_url = None
        
        # Clean up network bridges
        await self._cleanup_network_bridges(lab)
        
        lab.status = "stopped"
        return lab
    
    async def _cleanup_network_bridges(self, lab: NetworkLab):
        """Clean up network bridges created for the lab"""
        if self.system_type == "darwin":
            # No bridges to clean up on macOS (using user networking)
            print("macOS: No bridges to clean up (user networking)")
            return
            
        try:
            router = next(d for d in lab.devices if d.device_type == "router")
            for i in range(len(router.interfaces)):
                bridge_name = f"br-{router.id}-{i}"
                result = subprocess.run([
                    "sudo", "ip", "link", "delete", bridge_name
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"Cleaned up bridge {bridge_name}")
                else:
                    print(f"Bridge {bridge_name} cleanup: {result.stderr}")
        except Exception as e:
            print(f"Error cleaning up bridges: {e}")
    
    async def delete_lab(self, lab_id: str):
        """Delete a network lab and clean up resources"""
        if lab_id not in self.labs:
            raise HTTPException(status_code=404, detail="Lab not found")
            
        lab = self.labs[lab_id]
        
        # Stop lab first
        await self.stop_lab(lab_id)
        
        # Delete device images
        for device in lab.devices:
            image_path = Path(device.image_path)
            if image_path.exists():
                image_path.unlink()
        
        del self.labs[lab_id]
        return {"message": f"Lab {lab_id} deleted successfully"}
    
    def get_lab(self, lab_id: str) -> NetworkLab:
        """Get lab details"""
        if lab_id not in self.labs:
            raise HTTPException(status_code=404, detail="Lab not found")
        return self.labs[lab_id]
    
    def list_labs(self) -> List[NetworkLab]:
        """List all network labs"""
        return list(self.labs.values())
    
    def get_lab_config_script(self, lab_id: str) -> str:
        """Generate configuration script for the lab"""
        if lab_id not in self.labs:
            raise HTTPException(status_code=404, detail="Lab not found")
            
        lab = self.labs[lab_id]
        router = next(d for d in lab.devices if d.device_type == "router")
        
        system_note = ""
        if self.system_type == "darwin":
            system_note = """
# ===== MACOS NETWORKING NOTE =====
# Running on macOS with user networking mode.
# Devices can communicate with the host but inter-VM communication
# may be limited. For full network isolation, use Linux with bridge networking.
"""
        
        config_script = f"""
# Task 2 Network Lab Configuration Script
# Lab: {lab.name}
# System: {self.system_type.upper()}
{system_note}

# ===== ACCESS INFORMATION =====
# Router: VNC port {router.vnc_port} | Guacamole: {router.guacamole_url or 'Not available'}
"""
        
        for device in lab.devices:
            if device.device_type == "pc":
                config_script += f"# {device.name}: VNC port {device.vnc_port} | Guacamole: {device.guacamole_url or 'Not available'}\n"
        
        config_script += f"""

# ===== CISCO ROUTER CONFIGURATION =====
# Connect to router via VNC on port {router.vnc_port} or Guacamole
# Use the following commands in router CLI:

enable
configure terminal

# Configure GigabitEthernet0/0 (Network 192.168.1.0/24)
interface GigabitEthernet0/0
ip address 192.168.1.1 255.255.255.0
no shutdown
exit

# Configure GigabitEthernet0/1 (Network 192.168.2.0/24)  
interface GigabitEthernet0/1
ip address 192.168.2.1 255.255.255.0
no shutdown
exit

# Enable IP routing
ip routing

# Save configuration
write memory
exit

# ===== TINYCORE LINUX PC CONFIGURATION =====
"""
        
        for device in lab.devices:
            if device.device_type == "pc":
                interface = device.interfaces[0]
                gateway = "192.168.1.1" if interface.network == "192.168.1.0/24" else "192.168.2.1"
                
                config_script += f"""
# {device.name} Configuration (VNC port {device.vnc_port})
# Connect via VNC or Guacamole and run these commands in TinyCore Linux:

# First, check available network interfaces:
ifconfig -a

# Configure the network interface (usually eth0):
sudo ifconfig eth0 {interface.ip_address} netmask {interface.subnet_mask} up

# Add default gateway:
sudo route add default gw {gateway}

# Verify configuration:
ifconfig eth0
route -n

# Test connectivity:
ping -c 4 {gateway}  # Ping gateway (router)

# Optional: Make configuration persistent (TinyCore-specific):
# echo "ifconfig eth0 {interface.ip_address} netmask {interface.subnet_mask} up" >> /opt/bootlocal.sh
# echo "route add default gw {gateway}" >> /opt/bootlocal.sh
# filetool.sh -b  # Backup configuration
"""
        
        networking_note = ""
        if self.system_type == "darwin":
            networking_note = """
# ===== MACOS CONNECTIVITY NOTES =====
# Due to user networking mode on macOS:
# - Each VM can reach the host system
# - Inter-VM communication may be limited
# - Use port forwarding for specific services if needed
# - For full network simulation, consider using Linux host
"""
        
        config_script += f"""
# ===== CONNECTIVITY TESTING =====
# From PC1 (192.168.1.2):
ping 192.168.1.1    # Ping router interface
ping 192.168.2.1    # Ping router other interface  
ping 192.168.2.2    # Ping PC2 (should work if routing is correct)

# From PC2 (192.168.2.2):
ping 192.168.2.1    # Ping router interface
ping 192.168.1.1    # Ping router other interface
ping 192.168.1.2    # Ping PC1 (should work if routing is correct)
{networking_note}

# ===== GUACAMOLE ACCESS =====
# All devices are accessible via Guacamole web interface
# Navigate to: {self.guacamole_url}/guacamole
# Login: {self.guacamole_username} / {self.guacamole_password}
"""
        
        return config_script

# Global instance
network_lab_manager = NetworkLabManager()