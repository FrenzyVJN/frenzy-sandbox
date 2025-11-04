#!/bin/bash

# Network Lab Bridge Setup Script
# This script helps set up network bridges for QEMU network labs

echo "Setting up network bridges for Task 2 lab..."

# Function to create a bridge if it doesn't exist
create_bridge() {
    local bridge_name=$1
    local bridge_ip=$2
    
    if ! ip link show "$bridge_name" &> /dev/null; then
        echo "Creating bridge: $bridge_name"
        sudo ip link add name "$bridge_name" type bridge
        sudo ip link set dev "$bridge_name" up
        
        if [ -n "$bridge_ip" ]; then
            sudo ip addr add "$bridge_ip" dev "$bridge_name"
        fi
        
        echo "Bridge $bridge_name created successfully"
    else
        echo "Bridge $bridge_name already exists"
    fi
}

# Function to cleanup bridges
cleanup_bridges() {
    echo "Cleaning up network bridges..."
    
    # Find and remove lab bridges
    for bridge in $(ip link show type bridge | grep -o 'br-[^:]*'); do
        if [[ $bridge == br-* ]]; then
            echo "Removing bridge: $bridge"
            sudo ip link delete "$bridge" 2>/dev/null || true
        fi
    done
    
    echo "Bridge cleanup completed"
}

# Main script logic
case "$1" in
    "setup")
        echo "Setting up default bridges for network labs..."
        # These will be created dynamically by the lab manager
        echo "Bridges will be created automatically when labs start"
        ;;
    "cleanup")
        cleanup_bridges
        ;;
    "status")
        echo "Current network bridges:"
        ip link show type bridge
        ;;
    *)
        echo "Usage: $0 {setup|cleanup|status}"
        echo "  setup   - Prepare system for network labs"
        echo "  cleanup - Remove all lab bridges"
        echo "  status  - Show current bridges"
        exit 1
        ;;
esac

echo "Done!"