import requests

payload = {
    "title": "CRITICAL: Auth Service Down",
    "description": "Users are reporting 500 Internal Server Errors when trying to log in. We suspect a missing environment variable or bad config."
}

print("🚨 Sending Alert to Autonomous System...")
response = requests.post("http://localhost:8000/github-webhook", json=payload)

print(f"Server Response: {response.status_code}")
print(response.json())