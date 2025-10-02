#!/usr/bin/env python3

import subprocess
import os
import signal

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

# Test the function with the existing VMs
test_disk_names = [
    "vm-219bd3ed-0195-4849-a209-653478e5ef35.qcow2",
    "vm-5d60400a-186b-4252-9572-b3c9e81e9cb6.qcow2"
]

print("Testing QEMU process finder:")
for disk_name in test_disk_names:
    pid = find_qemu_process_by_disk_image(disk_name)
    if pid:
        print(f"✅ Found QEMU process for {disk_name}: PID {pid}")
    else:
        print(f"❌ Could not find QEMU process for {disk_name}")

# Also show all QEMU processes for comparison
print("\nAll QEMU processes running:")
result = subprocess.run(["ps", "-ef"], capture_output=True, text=True)
for line in result.stdout.split('\n'):
    if 'qemu-system' in line and 'grep' not in line:
        print(line)