import time
 
import requests
 
BASE = "http://localhost:5000"
 
print("--- Scanning attendees (A1 is scanned twice: duplicate case) ---")
for aid in ["A1", "A2", "A1"]:
    r = requests.post(f"{BASE}/scan", json={"attendee_id": aid})
    print(aid, "->", r.status_code, r.json())
    time.sleep(0.3)
 
print("\n--- Waiting for the async 'vendor' to finish printing ---")
time.sleep(3)
 
print("\n--- Final status ---")
for aid in ["A1", "A2", "A3"]:
    r = requests.get(f"{BASE}/status/{aid}")
    print(aid, "->", r.json())