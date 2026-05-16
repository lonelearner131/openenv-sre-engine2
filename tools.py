import os
import requests
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()
OPENENV_URL = "http://localhost:7860/step"

@tool("Query Simulator Logs")
def query_simulator_logs(service_name: str) -> str:
    """Useful to check the logs of a microservice. Input must be the exact service name (e.g., 'auth_service')."""
    try:
        payload = {"command": "query_logs", "target": service_name.strip(), "proposed_fix": None}
        response = requests.post(OPENENV_URL, json=payload, timeout=10)
        return response.json()["observation"]["last_command_output"]
    except Exception as e:
        return f"CRITICAL ERROR: {str(e)}"

@tool("Inspect Simulator Config")
def inspect_simulator_config(file_name: str) -> str:
    """Useful to read configuration files. Input must be the exact file name (e.g., 'db_config.json')."""
    try:
        payload = {"command": "inspect_config", "target": file_name.strip(), "proposed_fix": None}
        response = requests.post(OPENENV_URL, json=payload, timeout=10)
        return response.json()["observation"]["last_command_output"]
    except Exception as e:
        return f"CRITICAL ERROR: {str(e)}"

@tool("Submit Simulator Resolution")
def submit_resolution(input_str: str) -> str:
    """Submits a fix. Input MUST be a single string separated by a pipe '|'. Example: 'auth_service | Set JWT_SECRET in env'"""
    try:
        parts = input_str.split("|")
        target = parts[0].strip()
        fix = parts[1].strip() if len(parts) > 1 else ""
        
        payload = {"command": "submit_resolution", "target": target, "proposed_fix": fix}
        response = requests.post(OPENENV_URL, json=payload, timeout=10)
        data = response.json()
        output = data["observation"]["last_command_output"]
        reward = data.get("reward", 0.0)
        return f"Simulator Response: {output} | Reward Score: {reward}/1.0"
    except Exception as e:
        return f"CRITICAL ERROR: {str(e)}"

@tool("Web Search")
def web_search(query: str) -> str:
    """Searches the internet for solutions. Input is your search query string."""
    try:
        tavily_key = os.getenv("TAVILY_API_KEY")
        if not tavily_key: return "ERROR: TAVILY_API_KEY is missing."
        payload = {"api_key": tavily_key, "query": query, "search_depth": "basic"}
        response = requests.post("https://api.tavily.com/search", json=payload, timeout=15)
        results = response.json().get("results", [])
        if not results: return "Web search returned no results."
        return "\n\n".join([f"Title: {r['title']}\nContent: {r['content']}" for r in results[:3]])
    except Exception as e:
        return f"CRITICAL ERROR: {str(e)}"

@tool("Post to Slack")
def post_to_slack(message: str) -> str:
    """Posts final report to Slack. Input is the message string."""
    try:
        webhook_url = os.getenv("SLACK_WEBHOOK_URL")
        if not webhook_url: return "ERROR: SLACK_WEBHOOK_URL is missing."
        payload = {"text": f"🚨 *AUTONOMOUS SRE AGENT REPORT* 🚨\n{message}"}
        requests.post(webhook_url, json=payload, timeout=10)
        return "Successfully posted the incident report to Slack."
    except Exception as e:
        return f"CRITICAL ERROR: {str(e)}"