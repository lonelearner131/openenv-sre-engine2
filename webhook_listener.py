import uvicorn
from fastapi import FastAPI, BackgroundTasks, Request
from agent_pipeline import run_incident_response

app = FastAPI()

def run_agents_in_background(issue_description: str):
    """This function runs invisibly in the background so the webhook doesn't hang."""
    print(f"\n[SYSTEM] Background task started for alert: {issue_description}")
    try:
        run_incident_response(issue_description)
        print("\n[SYSTEM] Background task completed successfully!")
    except Exception as e:
        print(f"\n[SYSTEM] FATAL ERROR in agent pipeline: {str(e)}")

@app.post("/github-webhook", status_code=202)
async def handle_github_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Receives the webhook from GitHub (or a manual test payload), 
    and starts the agents asynchronously.
    """
    payload = await request.json()
    
    # Try to extract data like a real GitHub issue payload
    issue_data = payload.get("issue", {})
    issue_title = issue_data.get("title", "")
    issue_body = issue_data.get("body", "")
    
    # Fallback just in case we send a simple test payload later
    if not issue_title:
        issue_title = payload.get("title", "CRITICAL PagerDuty Alert")
        issue_body = payload.get("description", "Unknown error in production.")
        
    full_description = f"Alert Title: {issue_title}\nDetails: {issue_body}"
    
    print(f"\n[WEBHOOK RECEIVED] Incoming alert: {issue_title}")
    
    # Toss the heavy lifting to a background thread
    background_tasks.add_task(run_agents_in_background, full_description)
    
    # Instantly return success to the sender
    return {
        "status": "Accepted", 
        "message": "Incident Commander activated. Workflow running asynchronously."
    }

if __name__ == "__main__":
    # Run the webhook listener on port 8000 (OpenEnv is on 7860)
    print("🎧 Webhook listener starting on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)