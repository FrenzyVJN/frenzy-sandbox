
import asyncio
import shutil
import uuid
import os
import signal
import requests
import base64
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

    # Create Guacamole connection
    guacamole_url = await create_guacamole_connection(vm_id, vnc_port)

    # Store VM info
    vms[vm_id] = {
        "id": vm_id,
        "vnc_port": vnc_port,
        "disk_image": str(new_image_path),
        "process_pid": process.pid,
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
        # Kill the QEMU process
        if vm["process_pid"]:
            try:
                os.kill(vm["process_pid"], signal.SIGTERM)
            except ProcessLookupError:
                # Process already dead
                pass
        
        # Remove the disk image
        disk_path = Path(vm["disk_image"])
        if disk_path.exists():
            disk_path.unlink()
        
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
        if vm["process_pid"]:
            try:
                os.kill(vm["process_pid"], signal.SIGTERM)
                vm["status"] = "stopped"
                vm["process_pid"] = None
            except ProcessLookupError:
                vm["status"] = "stopped"
                vm["process_pid"] = None
        
        return {"message": f"VM {vm_id} stopped successfully", "status": vm["status"]}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error stopping VM: {str(e)}")

if __name__ == "__main__":
    # To run this app:
    # 1. pip install -r requirements.txt
    # 2. uvicorn main:app --reload --host 0.0.0.0 --port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
