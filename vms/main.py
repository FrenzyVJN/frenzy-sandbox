import asyncio
import shutil
import uuid
import os
import signal
import requests
import subprocess
import time
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from url_fix import encode_guac_client_id
app = FastAPI()

# --- In-memory state ---
vms = {}
next_vnc_port = 5902

# --- Guacamole Configuration ---
GUACAMOLE_URL = "http://localhost:8080"
GUACAMOLE_USERNAME = "guacadmin"
GUACAMOLE_PASSWORD = "guacadmin"

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper Functions ---
def get_next_available_port():
    global next_vnc_port
    port = next_vnc_port
    next_vnc_port += 1
    return port

def find_qemu_process_by_disk_image(disk_image_name: str):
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

def kill_qemu_process(vm_id, disk_image_name):
    try:
        pid = find_qemu_process_by_disk_image(disk_image_name)
        if pid:
            print(f"Found QEMU process PID {pid} for VM {vm_id}")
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
            print(f"Could not find QEMU process for VM {vm_id}")
            return False
    except ProcessLookupError:
        return True
    except Exception as e:
        print(f"Error killing QEMU process for VM {vm_id}: {e}")
        return False

async def create_guacamole_connection(vm_id: str, vnc_port: int):
    try:
        auth_data = {"username": GUACAMOLE_USERNAME, "password": GUACAMOLE_PASSWORD}
        auth_response = requests.post(
            f"{GUACAMOLE_URL}/guacamole/api/tokens", data=auth_data, timeout=10
        )
        if auth_response.status_code != 200:
            return None
        token = auth_response.json().get("authToken")

        connection_data = {
            "name": f"VM-{vm_id[:8]}",
            "protocol": "vnc",
            "parameters": {
                "hostname": "host.docker.internal",  # adjust for your setup
                "port": str(vnc_port),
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
            f"{GUACAMOLE_URL}/guacamole/api/session/data/mysql/connections",
            json=connection_data,
            headers=headers,
            timeout=10,
        )

        if create_response.status_code == 200:
            connection_id = create_response.json().get("identifier")
            encoded_id = encode_guac_client_id(int(connection_id))
            return f"{GUACAMOLE_URL}/guacamole/#/client/{encoded_id}?token={token}"

        return None
    except Exception as e:
        print(f"Error creating Guacamole connection: {e}")
        return None

async def delete_guacamole_connection(vm_id: str):
    try:
        auth_data = {"username": GUACAMOLE_USERNAME, "password": GUACAMOLE_PASSWORD}
        auth_response = requests.post(
            f"{GUACAMOLE_URL}/guacamole/api/tokens", data=auth_data, timeout=10
        )
        if auth_response.status_code != 200:
            return False
        token = auth_response.json().get("authToken")
        headers = {"Guacamole-Token": token}

        connections_response = requests.get(
            f"{GUACAMOLE_URL}/guacamole/api/session/data/mysql/connections",
            headers=headers,
            timeout=10,
        )

        if connections_response.status_code == 200:
            connections = connections_response.json()
            connection_name = f"VM-{vm_id[:8]}"
            for conn_id, conn_data in connections.items():
                if conn_data.get("name") == connection_name:
                    delete_response = requests.delete(
                        f"{GUACAMOLE_URL}/guacamole/api/session/data/mysql/connections/{conn_id}",
                        headers=headers,
                        timeout=10,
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
    vm_id = str(uuid.uuid4())
    vnc_port = get_next_available_port()

    base_image_path = Path("base.qcow2")
    if not base_image_path.exists():
        raise HTTPException(status_code=500, detail="Base image 'base.qcow2' not found.")

    new_image_path = Path(f"vm-{vm_id}.qcow2")
    shutil.copy(base_image_path, new_image_path)

    command = [
        "qemu-system-x86_64",
        "-m", "2G",
        "-smp", "2",
        "-hda", str(new_image_path),
        "-vnc", f"0.0.0.0:{vnc_port - 5900}",
        "-net", "nic",
        "-net", "user",
        "-daemonize"
    ]

    process = await asyncio.create_subprocess_exec(
        *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    await asyncio.sleep(2)

    actual_pid = find_qemu_process_by_disk_image(str(new_image_path))
    guacamole_url = await create_guacamole_connection(vm_id, vnc_port)
    print(f"Created VM {vm_id} with PID {actual_pid} and Guacamole URL {guacamole_url}")
    vms[vm_id] = {
        "id": vm_id,
        "vnc_port": vnc_port,
        "disk_image": str(new_image_path),
        "process_pid": actual_pid,
        "status": "running",
        "guacamole_url": guacamole_url,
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
        },
    }

@app.get("/api/vms")
async def get_vms():
    return list(vms.values())

@app.get("/api/vms/{vm_id}")
async def get_vm_details(vm_id: str):
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    return vms[vm_id]

@app.delete("/api/vms/{vm_id}")
async def delete_vm(vm_id: str):
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    vm = vms[vm_id]
    try:
        disk_image_name = Path(vm["disk_image"]).name
        kill_qemu_process(vm_id, disk_image_name)
        disk_path = Path(vm["disk_image"])
        if disk_path.exists():
            disk_path.unlink()
        await delete_guacamole_connection(vm_id)
        del vms[vm_id]
        return {"message": f"VM {vm_id} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting VM: {str(e)}")

@app.post("/api/vms/{vm_id}/stop")
async def stop_vm(vm_id: str):
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    vm = vms[vm_id]
    try:
        disk_image_name = Path(vm["disk_image"]).name
        process_killed = kill_qemu_process(vm_id, disk_image_name)
        if process_killed:
            vm["status"] = "stopped"
            vm["process_pid"] = None
        else:
            vm["status"] = "unknown"
        return {"message": f"VM {vm_id} stopped", "status": vm["status"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error stopping VM: {str(e)}")

@app.post("/api/vms/{vm_id}/start")
async def start_vm(vm_id: str):
    if vm_id not in vms:
        raise HTTPException(status_code=404, detail="VM not found.")
    vm = vms[vm_id]
    if vm["status"] == "running":
        return {"message": f"VM {vm_id} already running", "status": vm["status"]}
    try:
        disk_path = Path(vm["disk_image"])
        if not disk_path.exists():
            raise HTTPException(status_code=404, detail="VM disk image not found.")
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
        subprocess.run(qemu_command, capture_output=True, text=True, check=True)
        await asyncio.sleep(2)
        disk_image_name = Path(vm["disk_image"]).name
        actual_pid = find_qemu_process_by_disk_image(disk_image_name)
        vm["process_pid"] = actual_pid
        vm["status"] = "running"
        guacamole_url = await create_guacamole_connection(vm_id, vnc_port)
        vm["guacamole_url"] = guacamole_url
        return {
            "message": f"VM {vm_id} started successfully",
            "status": vm["status"],
            "process_pid": vm["process_pid"],
            "guacamole_url": guacamole_url,
        }
    except Exception as e:
        vm["status"] = "stopped"
        raise HTTPException(status_code=500, detail=f"Error starting VM: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
