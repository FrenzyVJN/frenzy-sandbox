#!/usr/bin/env python3

import subprocess
import os
import signal
import time

def find_qemu_process_by_disk_image(disk_image_name: str):
    """
    Find QEMU process PID by searching for the disk image filename in the command line.
    Returns the PID if found, None otherwise.
    """
    try:
        result = subprocess.run(
            ["ps", "-eo", "pid,command"],
            capture_output=True,
            text=True,
            check=True
        )
        
        lines = result.stdout.strip().split('\n')[1:]  # Skip header
        
        for line in lines:
            if 'qemu-system' in line and disk_image_name in line:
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
        print(f"Sent SIGTERM to process {pid}")
        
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
            print(f"Process {pid} terminated successfully")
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

# Test with one of the existing VMs
test_vm_id = "test-vm-1"
test_disk_name = "vm-219bd3ed-0195-4849-a209-653478e5ef35.qcow2"

print(f"🧪 Testing kill_qemu_process function:")
print(f"VM ID: {test_vm_id}")
print(f"Disk image: {test_disk_name}")
print()

# Show processes before
print("📋 QEMU processes BEFORE termination:")
result = subprocess.run(["ps", "-ef"], capture_output=True, text=True)
for line in result.stdout.split('\n'):
    if 'qemu-system' in line and 'grep' not in line:
        print(line)

print("\n🔥 Attempting to kill QEMU process...")
success = kill_qemu_process(test_vm_id, test_disk_name)

print(f"\n✅ Kill operation successful: {success}")

print("\n📋 QEMU processes AFTER termination:")
result = subprocess.run(["ps", "-ef"], capture_output=True, text=True)
qemu_processes = []
for line in result.stdout.split('\n'):
    if 'qemu-system' in line and 'grep' not in line:
        qemu_processes.append(line)

if qemu_processes:
    for line in qemu_processes:
        print(line)
else:
    print("No QEMU processes found - all terminated successfully!")