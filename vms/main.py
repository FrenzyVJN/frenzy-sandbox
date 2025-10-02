
import asyncio
import shutil
import uuid
import os
import signal
import requests
import base64
import subprocess
import time
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI()

# --- In-memory state ---
# In a real application, you would use a database.
vms = {}
next_vnc_port = 5902

# --- Guacamole Configuration ---
GUACAMOLE_URL = "http://localhost:8080"
GUACAMOLE_USERNAME = "guacadmin"
GUACAMOLE_PASSWORD = "guacadmin"

# --- CORS Middleware ---
# Allows your frontend to talk to this backend.
# IMPORTANT: In production, restrict the origins to your actual frontend URL.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# --- Helper Functions ---
def get_next_available_port():
    """Finds the next available VNC port."""
    global next_vnc_port
    # In a real app, you'd also check if the port is actually free on the OS.
    port = next_vnc_port
    next_vnc_port += 1
    return port

def find_qemu_process_by_disk_image(disk_image_name: str):
    """
    Find QEMU process PID by searching for the disk image filename in the command line.
    Returns the PID if found, None otherwise.
    """
    try:
        # Use ps to get all processes with their full command lines
        result = subprocess.run(
            ["ps", "-eo", "pid,command"],
            capture_output=True,
            text=True,
            check=True
        )
        
        lines = result.stdout.strip().split('\n')[1:]  # Skip header
        
        for line in lines:
            if 'qemu-system' in line and disk_image_name in line:
                # Extract PID from the beginning of the line
                pid_str = line.strip().split()[0]
                try:
                    return int(pid_str)
                except ValueError:
                    continue
        
        return None
    
    except subprocess.CalledProcessError as e:
        print(f"Error running ps command: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error finding QEMU process: {e}")
        return None

def kill_qemu_process(vm_id: str, disk_image_name: str) -> bool:
    """
    Kill QEMU process by finding it using the disk image name.
    Returns True if process was found and killed, False otherwise.
    """
    try:
        pid = find_qemu_process_by_disk_image(disk_image_name)
        
        if pid is None:
            print(f"No QEMU process found for VM {vm_id} with disk image {disk_image_name}")
            return False
        
        print(f"Found QEMU process for VM {vm_id}: PID {pid}")
        
        # Try to terminate gracefully first
        os.kill(pid, signal.SIGTERM)
        
        # Give it a moment to terminate
        time.sleep(2)
        
        # Check if it's still running
        try:
            os.kill(pid, 0)  # This doesn't kill, just checks if process exists
            print(f"Process {pid} still running, forcing termination")
            os.kill(pid, signal.SIGKILL)
            time.sleep(1)
        except ProcessLookupError:
            # Process is already dead, which is what we want
            pass
        
        print(f"Successfully terminated QEMU process {pid} for VM {vm_id}")
        return True
    
    except ProcessLookupError:
        print(f"Process already terminated for VM {vm_id}")
        return True
    except PermissionError:
        print(f"Permission denied killing process for VM {vm_id}")
        return False
    except Exception as e:
        print(f"Error killing QEMU process for VM {vm_id}: {e}")
        return False

def kill_qemu_process(vm_id, disk_image_name):
    """Kill QEMU process by finding it via disk image name."""
    try:
        pid = find_qemu_process_by_disk_image(disk_image_name)
        if pid:
            print(f"Found QEMU process PID {pid} for VM {vm_id}")
            os.kill(pid, signal.SIGTERM)
            
            # Wait a bit and check if process is still running
            time.sleep(1)
            try:
                os.kill(pid, 0)  # Check if process still exists
                print(f"Process {pid} still running, sending SIGKILL")
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                print(f"Process {pid} terminated successfully")
            return True
        else:
            print(f"Could not find QEMU process for VM {vm_id}")
            return False
    except ProcessLookupError:
        print(f"Process already terminated for VM {vm_id}")
        return True
    except Exception as e:
        print(f"Error killing QEMU process for VM {vm_id}: {e}")
        return False

async def create_guacamole_connection(vm_id: str, vnc_port: int):
    """Creates a VNC connection in Guacamole and returns the access URL."""
    try:
        # Get Guacamole auth token
        auth_data = {
            "username": GUACAMOLE_USERNAME,
            "password": GUACAMOLE_PASSWORD
        }
        
        auth_response = requests.post(
            f"{GUACAMOLE_URL}/guacamole/api/tokens",
            data=auth_data,
            timeout=10
        )
        
        if auth_response.status_code != 200:
            return None
            
        token = auth_response.json().get("authToken")
        
        # Create VNC connection configuration
        connection_data = {
            "name": f"VM-{vm_id[:8]}",
            "protocol": "vnc",
            "parameters": {
                "hostname": "192.168.29.162",  # For Docker Desktop on Mac
                "port": str(vnc_port),
                "password": "",  # No VNC password by default
                "color-depth": "24",
                "cursor": "remote",
                "autoretry": "5"
            },
            "attributes": {
                "max-connections": "2",
                "max-connections-per-user": "1"
            }
        }
        
        # Create the connection
        headers = {
            "Content-Type": "application/json",
            "Guacamole-Token": token
        }
        
        create_response = requests.post(
            f"{GUACAMOLE_URL}/guacamole/api/session/data/mysql/connections",
            json=connection_data,
            headers=headers,
            timeout=10
        )
        
        if create_response.status_code == 200:
            connection_id = create_response.json().get("identifier")
            # Return the direct access URL
            return f"{GUACAMOLE_URL}/guacamole/#/client/{connection_id}"
        
        return None
        
    except Exception as e:
        print(f"Error creating Guacamole connection: {e}")
        return None

async def delete_guacamole_connection(vm_id: str):
    """Deletes a VNC connection from Guacamole."""
    try:
        # Get auth token
        auth_data = {
            "username": GUACAMOLE_USERNAME,
            "password": GUACAMOLE_PASSWORD
        }
        
        auth_response = requests.post(
            f"{GUACAMOLE_URL}/guacamole/api/tokens",
            data=auth_data,
            timeout=10
        )
        
        if auth_response.status_code != 200:
            return False
            
        token = auth_response.json().get("authToken")
        headers = {"Guacamole-Token": token}
        
        # Get all connections to find ours
        connections_response = requests.get(
            f"{GUACAMOLE_URL}/guacamole/api/session/data/mysql/connections",
            headers=headers,
            timeout=10
        )
        
        if connections_response.status_code == 200:
            connections = connections_response.json()
            connection_name = f"VM-{vm_id[:8]}"
            
            for conn_id, conn_data in connections.items():
                if conn_data.get("name") == connection_name:
                    # Delete the connection
                    delete_response = requests.delete(
                        f"{GUACAMOLE_URL}/guacamole/api/session/data/mysql/connections/{conn_id}",
                        headers=headers,
                        timeout=10
                    )
                    return delete_response.status_code == 204
        
        return False
        
    except Exception as e:
        print(f"Error deleting Guacamole connection: {e}")
        return False

@app.get("/health")
async def health_check():
    return {"status": "ok"}

# --- API Endpoints ---
@app.post("/api/vms")
async def create_vm():
    """
    Creates and launches a new QEMU virtual machine.
    """
    vm_id = str(uuid.uuid4())
    vnc_port = get_next_available_port()

    base_image_path = Path("base.qcow2")
    if not base_image_path.exists():
        raise HTTPException(status_code=500, detail="Base image 'base.qcow2' not found.")

    # Create a new disk image for the VM by copying the base image
    new_image_path = Path(f"vm-{vm_id}.qcow2")
    shutil.copy(base_image_path, new_image_path)

    # Construct the QEMU command
    command = [
        "qemu-system-x86_64",
        "-m", "2G",  # Smaller memory for multiple VMs
        "-smp", "2",
        "-hda", str(new_image_path),
        "-vnc", f"0.0.0.0:{vnc_port - 5900}", # VNC display number is port - 5900
        "-net", "nic",
        "-net", "user",
        "-daemonize" # Runs the VM in the background
    ]

    # Launch the VM process
    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    # Wait a moment for the daemonized process to start
    await asyncio.sleep(2)
    
    # Find the actual QEMU daemon PID
    actual_pid = find_qemu_process_by_disk_image(str(new_image_path))

    # Create Guacamole connection
    guacamole_url = await create_guacamole_connection(vm_id, vnc_port)

    # Store VM info
    vms[vm_id] = {
        "id": vm_id,
        "vnc_port": vnc_port,
        "disk_image": str(new_image_path),
        "process_pid": actual_pid,  # Store the actual daemon PID
        "status": "running",
        "guacamole_url": guacamole_url
    }

    return {
        "id": vm_id, 
        "vnc_port": vnc_port, 
        "status": "creating",
        "guacamole_url": guacamole_url,
        "access_info": {
            "vnc_direct": f"vnc://localhost:{vnc_port}",
            "guacamole_web": guacamole_url or f"{GUACAMOLE_URL}/guacamole",
            "note": "VM may take 30-60 seconds to fully boot"
        }
    }

@app.get("/api/vms")
async def get_vms():
    """
    Returns a list of all managed VMs.
    """
    return list(vms.values())

@app.get("/api/vms/{vm_id}")
async def get_vm_details(vm_id: str):
    """
    Returns details for a specific VM.
    """
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    return vms[vm_id]

@app.delete("/api/vms/{vm_id}")
async def delete_vm(vm_id: str):
    """
    Stops and deletes a VM, including its disk image and Guacamole connection.
    """
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    
    vm = vms[vm_id]
    
    try:
        # Kill the QEMU process using our improved method
        disk_image_name = Path(vm["disk_image"]).name
        process_killed = kill_qemu_process(vm_id, disk_image_name)
        
        if not process_killed:
            print(f"Warning: Could not kill QEMU process for VM {vm_id}")
        
        # Remove the disk image
        disk_path = Path(vm["disk_image"])
        if disk_path.exists():
            disk_path.unlink()
            print(f"Deleted disk image: {disk_path}")
        
        # Delete Guacamole connection
        await delete_guacamole_connection(vm_id)
        
        # Remove from memory
        del vms[vm_id]
        
        return {"message": f"VM {vm_id} deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting VM: {str(e)}")

@app.post("/api/vms/{vm_id}/stop")
async def stop_vm(vm_id: str):
    """
    Stops a VM without deleting it.
    """
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    
    vm = vms[vm_id]
    
    try:
        # Kill the QEMU process using our improved method
        disk_image_name = Path(vm["disk_image"]).name
        process_killed = kill_qemu_process(vm_id, disk_image_name)
        
        if process_killed:
            vm["status"] = "stopped"
            vm["process_pid"] = None
            print(f"Successfully stopped VM {vm_id}")
        else:
            print(f"Warning: Could not stop QEMU process for VM {vm_id}")
            vm["status"] = "unknown"
        
        return {"message": f"VM {vm_id} stopped successfully", "status": vm["status"]}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error stopping VM: {str(e)}")

@app.post("/api/vms/{vm_id}/start")
async def start_vm(vm_id: str):
    """
    Starts a stopped VM by creating a new QEMU process.
    """
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    
    vm = vms[vm_id]
    
    if vm["status"] == "running":
        return {"message": f"VM {vm_id} is already running", "status": vm["status"]}
    
    try:
        # Check if disk image still exists
        disk_path = Path(vm["disk_image"])
        if not disk_path.exists():
            raise HTTPException(status_code=404, detail="VM disk image not found. VM may have been corrupted.")
        
        # Start the QEMU process
        vnc_port = vm["vnc_port"]
        vnc_display = vnc_port - 5900
        
        qemu_command = [
            "qemu-system-x86_64",
            "-m", "2G",
            "-smp", "2",
            "-hda", str(disk_path),
            "-vnc", f"0.0.0.0:{vnc_display}",
            "-net", "nic",
            "-net", "user",
            "-daemonize"
        ]
        
        print(f"Starting VM {vm_id} with command: {' '.join(qemu_command)}")
        
        process = subprocess.run(qemu_command, capture_output=True, text=True, check=True)
        
        # Wait a moment for the daemonized process to start
        await asyncio.sleep(2)
        
        # Find the actual QEMU process PID
        disk_image_name = Path(vm["disk_image"]).name
        actual_pid = find_qemu_process_by_disk_image(disk_image_name)
        
        if actual_pid:
            vm["process_pid"] = actual_pid
            vm["status"] = "running"
            print(f"VM {vm_id} started successfully with PID {actual_pid}")
        else:
            vm["status"] = "unknown"
            print(f"VM {vm_id} may have started but PID could not be determined")
        
        # Create new Guacamole connection
        await create_guacamole_connection(vm_id, vnc_port)
        guacamole_url = f"http://localhost:8080/guacamole/#/client/{vm_id}"
        vm["guacamole_url"] = guacamole_url
        
        return {
            "message": f"VM {vm_id} started successfully",
            "status": vm["status"],
            "process_pid": vm["process_pid"],
            "guacamole_url": guacamole_url
        }
    
    except subprocess.CalledProcessError as e:
        error_msg = f"Failed to start QEMU process: {e.stderr if e.stderr else str(e)}"
        print(f"Error starting VM {vm_id}: {error_msg}")
        vm["status"] = "stopped"
        raise HTTPException(status_code=500, detail=error_msg)
    except Exception as e:
        error_msg = f"Error starting VM: {str(e)}"
        print(f"Error starting VM {vm_id}: {error_msg}")
        vm["status"] = "stopped"
        raise HTTPException(status_code=500, detail=error_msg)

if __name__ == "__main__":
    # To run this app:
    # 1. pip install -r requirements.txt
    # 2. uvicorn main:app --reload --host 0.0.0.0 --port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
