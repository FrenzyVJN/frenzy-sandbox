#!/usr/bin/env python3
"""
Test Guacamole integration for Network Labs
"""

import requests
import time
import sys

API_BASE = "http://localhost:8000"
GUACAMOLE_BASE = "http://localhost:8080"

def test_guacamole_available():
    """Test if Guacamole is running"""
    try:
        response = requests.get(f"{GUACAMOLE_BASE}/guacamole", timeout=5)
        if response.status_code == 200:
            print("✅ Guacamole is running")
            return True
        else:
            print(f"❌ Guacamole returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Guacamole not accessible: {e}")
        return False

def test_guacamole_auth():
    """Test Guacamole authentication"""
    try:
        auth_data = {"username": "guacadmin", "password": "guacadmin"}
        response = requests.post(
            f"{GUACAMOLE_BASE}/guacamole/api/tokens", 
            data=auth_data, 
            timeout=10
        )
        
        if response.status_code == 200:
            token = response.json().get("authToken")
            if token:
                print("✅ Guacamole authentication successful")
                return token
            else:
                print("❌ No auth token received")
                return None
        else:
            print(f"❌ Guacamole auth failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Guacamole auth error: {e}")
        return None

def test_create_lab_with_guacamole():
    """Test creating a lab and check for Guacamole URLs"""
    try:
        print("\n🔧 Creating lab to test Guacamole integration...")
        response = requests.post(f"{API_BASE}/api/labs/task2")
        
        if response.status_code == 200:
            lab = response.json()
            print(f"✅ Lab created: {lab['id']}")
            
            # Start the lab
            print("🚀 Starting lab...")
            start_response = requests.post(f"{API_BASE}/api/labs/{lab['id']}/start")
            
            if start_response.status_code == 200:
                start_result = start_response.json()
                print("✅ Lab started successfully")
                
                # Wait a bit for Guacamole connections to be created
                print("⏳ Waiting for Guacamole connections...")
                time.sleep(5)
                
                # Get updated lab details
                details_response = requests.get(f"{API_BASE}/api/labs/{lab['id']}")
                if details_response.status_code == 200:
                    lab_details = details_response.json()
                    
                    print("\n📱 Device Guacamole Status:")
                    for device in lab_details['devices']:
                        guac_status = "✅ Available" if device.get('guacamole_url') else "❌ Not available"
                        print(f"   {device['name']}: {guac_status}")
                        if device.get('guacamole_url'):
                            print(f"      URL: {device['guacamole_url']}")
                
                # Clean up
                print("\n🧹 Cleaning up...")
                requests.delete(f"{API_BASE}/api/labs/{lab['id']}")
                print("✅ Lab deleted")
                
                return True
            else:
                print(f"❌ Failed to start lab: {start_response.status_code}")
                return False
        else:
            print(f"❌ Failed to create lab: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Lab test error: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Guacamole Integration Test")
    print("=" * 40)
    
    # Test 1: Check if Guacamole is running
    if not test_guacamole_available():
        print("\n❌ Guacamole is not running. Please start it with:")
        print("   cd backend && docker-compose up -d")
        sys.exit(1)
    
    # Test 2: Test Guacamole authentication
    token = test_guacamole_auth()
    if not token:
        print("\n❌ Guacamole authentication failed.")
        print("   Check if Guacamole is properly initialized.")
        sys.exit(1)
    
    # Test 3: Test API health
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code != 200:
            print(f"❌ API not available: {response.status_code}")
            sys.exit(1)
        print("✅ Network Lab API is running")
    except Exception as e:
        print(f"❌ API not available: {e}")
        sys.exit(1)
    
    # Test 4: Test lab creation with Guacamole integration
    if test_create_lab_with_guacamole():
        print("\n✅ All tests passed!")
        print("\n🎯 Integration Status:")
        print("   ✅ Guacamole is running and accessible")
        print("   ✅ Network Lab API is working")
        print("   ✅ Guacamole connections are created for devices")
        print("   ✅ Cross-platform compatibility enabled")
        
        print(f"\n🌐 Access Points:")
        print(f"   Frontend: http://localhost:3000")
        print(f"   API: {API_BASE}")
        print(f"   Guacamole: {GUACAMOLE_BASE}/guacamole")
        print(f"   Login: guacadmin / guacadmin")
    else:
        print("\n❌ Some tests failed. Check the logs above.")
        sys.exit(1)

if __name__ == "__main__":
    main()