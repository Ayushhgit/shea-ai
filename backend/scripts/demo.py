import requests
import time
import sys

BASE_URL = "http://localhost:8000"

def main():
    print("Starting SHEA Autonomous Pipeline Demo...")
    
    # Start Workflow
    try:
        res = requests.post(f"{BASE_URL}/start-workflow")
        res.raise_for_status()
        data = res.json()
        workflow_id = data["workflow_id"]
        print(f"Workflow started successfully! ID: {workflow_id}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to backend. Is the FastAPI server running on port 8000?")
        sys.exit(1)

    print("\nPolling status (you should ideally watch the frontend at http://localhost:3000):")
    
    in_progress = True
    while in_progress:
        time.sleep(2)
        res = requests.get(f"{BASE_URL}/status/{workflow_id}")
        status_data = res.json()
        current_step = status_data.get("current_step", "Unknown")
        status = status_data.get("status")
        
        print(f" -> Current Step: {current_step}")
        if status == "completed":
            in_progress = False
            
    print("\nWorkflow Finished! Metrics:")
    metrics = requests.get(f"{BASE_URL}/metrics/{workflow_id}").json()
    print(metrics)

if __name__ == "__main__":
    main()
