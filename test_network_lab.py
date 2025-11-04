#!/usr/bin/env python3
"""
Test script for Network Lab functionality
Tests the Task 2 network lab creation and management
"""

import requests
import time
import json
import sys

API_BASE = "http://localhost:8000"

def test_health():
    """Test API health"""
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✅ API Health Check: OK")
            return True
        else:
            print(f"❌ API Health Check: Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ API Health Check: Error - {e}")
        return False

def test_create_task2_lab():
    """Test creating Task 2 lab"""
    try:
        print("\n🔧 Creating Task 2 Network Lab...")
        response = requests.post(f"{API_BASE}/api/labs/task2")
        
        if response.status_code == 200:
            lab = response.json()
            print(f"✅ Lab Created: {lab['name']}")
            print(f"   Lab ID: {lab['id']}")
            print(f"   Devices: {len(lab['devices'])}")
            print(f"   Networks: {lab['networks']}")
            
            # Print device details
            for device in lab['devices']:
                print(f"   📱 {device['name']} ({device['type']}) - VNC Port: {device['vnc_port']}")
                for iface in device['interfaces']:
                    print(f"      🔌 {iface['name']}: {iface['ip']}/{iface['subnet']}")
            
            return lab['id']
        else:
            print(f"❌ Lab Creation Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Lab Creation Error: {e}")
        return None

def test_list_labs():
    """Test listing labs"""
    try:
        print("\n📋 Listing Network Labs...")
        response = requests.get(f"{API_BASE}/api/labs")
        
        if response.status_code == 200:
            labs = response.json()
            print(f"✅ Found {len(labs)} labs")
            for lab in labs:
                print(f"   🧪 {lab['name']} ({lab['status']}) - {lab['device_count']} devices")
            return labs
        else:
            print(f"❌ List Labs Failed: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ List Labs Error: {e}")
        return []

def test_get_lab_details(lab_id):
    """Test getting lab details"""
    try:
        print(f"\n🔍 Getting Lab Details for {lab_id[:8]}...")
        response = requests.get(f"{API_BASE}/api/labs/{lab_id}")
        
        if response.status_code == 200:
            lab = response.json()
            print(f"✅ Lab Details Retrieved")
            print(f"   Name: {lab['name']}")
            print(f"   Status: {lab['status']}")
            print(f"   Created: {lab.get('created_at', 'Unknown')}")
            return lab
        else:
            print(f"❌ Get Lab Details Failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Get Lab Details Error: {e}")
        return None

def test_get_lab_config(lab_id):
    """Test getting lab configuration script"""
    try:
        print(f"\n📜 Getting Lab Configuration for {lab_id[:8]}...")
        response = requests.get(f"{API_BASE}/api/labs/{lab_id}/config")
        
        if response.status_code == 200:
            config = response.text
            print(f"✅ Configuration Script Retrieved ({len(config)} characters)")
            print("   Preview:")
            lines = config.split('\n')[:10]
            for line in lines:
                if line.strip():
                    print(f"   {line}")
            if len(config.split('\n')) > 10:
                print("   ... (truncated)")
            return config
        else:
            print(f"❌ Get Lab Config Failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Get Lab Config Error: {e}")
        return None

def test_start_lab(lab_id):
    """Test starting lab (WARNING: This will actually start VMs)"""
    try:
        print(f"\n🚀 Starting Lab {lab_id[:8]}...")
        print("   ⚠️  This will start actual VMs - make sure you have resources!")
        
        # Ask for confirmation
        confirm = input("   Continue? (y/N): ").lower().strip()
        if confirm != 'y':
            print("   Skipped lab start")
            return None
            
        response = requests.post(f"{API_BASE}/api/labs/{lab_id}/start")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Lab Started: {result['message']}")
            print(f"   Status: {result['status']}")
            for device in result['devices']:
                print(f"   📱 {device['name']}: {device['status']} (VNC: {device['vnc_url']})")
            return result
        else:
            print(f"❌ Start Lab Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Start Lab Error: {e}")
        return None

def test_stop_lab(lab_id):
    """Test stopping lab"""
    try:
        print(f"\n🛑 Stopping Lab {lab_id[:8]}...")
        response = requests.post(f"{API_BASE}/api/labs/{lab_id}/stop")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Lab Stopped: {result['message']}")
            return result
        else:
            print(f"❌ Stop Lab Failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Stop Lab Error: {e}")
        return None

def test_delete_lab(lab_id):
    """Test deleting lab"""
    try:
        print(f"\n🗑️  Deleting Lab {lab_id[:8]}...")
        
        # Ask for confirmation
        confirm = input("   This will permanently delete the lab. Continue? (y/N): ").lower().strip()
        if confirm != 'y':
            print("   Skipped lab deletion")
            return None
            
        response = requests.delete(f"{API_BASE}/api/labs/{lab_id}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Lab Deleted: {result['message']}")
            return result
        else:
            print(f"❌ Delete Lab Failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Delete Lab Error: {e}")
        return None

def main():
    """Main test function"""
    print("🧪 Network Lab API Test Suite")
    print("=" * 50)
    
    # Test 1: Health Check
    if not test_health():
        print("\n❌ API is not available. Make sure the server is running on port 8000.")
        sys.exit(1)
    
    # Test 2: Create Lab
    lab_id = test_create_task2_lab()
    if not lab_id:
        print("\n❌ Cannot continue without a lab. Exiting.")
        sys.exit(1)
    
    # Test 3: List Labs
    test_list_labs()
    
    # Test 4: Get Lab Details
    test_get_lab_details(lab_id)
    
    # Test 5: Get Lab Config
    test_get_lab_config(lab_id)
    
    # Test 6: Start Lab (Optional)
    print("\n" + "=" * 50)
    print("🚨 WARNING: The following tests will start actual VMs")
    print("   Make sure you have sufficient system resources")
    print("   and that QEMU/bridge networking is properly configured")
    
    start_test = input("\nRun VM start/stop tests? (y/N): ").lower().strip()
    if start_test == 'y':
        # Start lab
        start_result = test_start_lab(lab_id)
        
        if start_result:
            print(f"\n⏳ Waiting 10 seconds for VMs to initialize...")
            time.sleep(10)
            
            # Stop lab
            test_stop_lab(lab_id)
    
    # Test 7: Delete Lab (Optional)
    print("\n" + "=" * 50)
    delete_test = input("Delete the test lab? (y/N): ").lower().strip()
    if delete_test == 'y':
        test_delete_lab(lab_id)
    else:
        print(f"\n📝 Lab {lab_id[:8]} left for manual testing")
        print(f"   Use the frontend or API to manage it")
    
    print("\n✅ Test Suite Complete!")
    print("\n🎯 Next Steps:")
    print("   1. Open the frontend: http://localhost:3000")
    print("   2. Click 'Network Labs' button")
    print("   3. Create and manage Task 2 labs")
    print("   4. Use VNC to access devices and configure networking")

if __name__ == "__main__":
    main()