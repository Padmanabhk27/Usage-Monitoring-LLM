import requests
import time
import sys
import os

BASE_URL = "http://localhost:8000/api"
EMAIL = f"testuser_{int(time.time())}@example.com"
PASSWORD = "testpassword123"

def log(msg):
    print(f"[TEST] {msg}")

def test_flow():
    # 1. Register
    log("Registering new user...")
    res = requests.post(f"{BASE_URL}/auth/register", json={
        "email": EMAIL,
        "password": PASSWORD,
        "role": "admin" # Claiming admin for stats test
    })
    if res.status_code != 200:
        log(f"Registration failed: {res.text}")
        sys.exit(1)
    
    data = res.json()
    token = data["access_token"]
    role = data["role"]
    log(f"Registered successfully. Token acquired. Role: {role}")

    # 2. Login (Double check)
    log("Logging in...")
    res = requests.post(f"{BASE_URL}/auth/token", data={
        "username": EMAIL,
        "password": PASSWORD
    })
    if res.status_code != 200:
        log(f"Login failed: {res.text}")
        sys.exit(1)
    log("Login successful.")

    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Send Chat Message
    log("Sending chat message to Groq...")
    # Using a simple message. If API key is invalid, backend catches it but returns status 500 or error json.
    # Our code returns 500 on error.
    res = requests.post(f"{BASE_URL}/chat/send", json={
        "message": "Hello, how are you?"
    }, headers=auth_headers)
    
    if res.status_code == 200:
        chat_data = res.json()
        log(f"Chat response: {chat_data['response']}")
        log(f"Usage logged: {chat_data['usage']}")
    else:
        log(f"Chat failed (Expected if API Key is invalid status 500): {res.text}")
        # We continue even if chat fails to test admin stats (which should show empty or failed attempts if logged)
        # Actually our code only logs if successful cost calculation? 
        # Let's check logic: create_interaction is called AFTER groq_service returns.
        # If groq returns error, we raise 500 and DONT log interaction.
        pass

    # 4. Check Admin Stats
    log("Checking Admin Stats...")
    res = requests.get(f"{BASE_URL}/admin/stats", headers=auth_headers)
    if res.status_code != 200:
        log(f"Admin stats failed: {res.text}")
    else:
        stats = res.json()
        log(f"Stats received: {stats}")
        if stats['interaction_count'] > 0:
            log("SUCCESS: Interaction was logged.")
        else:
            log("WARNING: No interactions logged (Maybe chat failed due to key?).")

    # 5. Check User Usage
    log("Checking User Usage Breakdown...")
    res = requests.get(f"{BASE_URL}/admin/users-usage", headers=auth_headers)
    if res.status_code != 200:
        log(f"Users usage failed: {res.text}")
    else:
        usage = res.json()
        log(f"User usage data: {usage}")

if __name__ == "__main__":
    # Wait for server to be ready
    try:
        requests.get("http://localhost:8000")
    except:
        log("Server not up yet? Waiting 2s...")
        time.sleep(2)
    
    test_flow()
