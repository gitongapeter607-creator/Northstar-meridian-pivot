import threading
import time
import uuid
from enum import Enum
 
import requests
from flask import Flask, jsonify, request
 
app = Flask(__name__)
 
 
# ---------------------------------------------------------------------------
# Check-in state machine
# ---------------------------------------------------------------------------
class CheckInStatus(Enum):
    NOT_CHECKED_IN = "not_checked_in"
    PRINT_PENDING = "print_pending"
    CHECKED_IN = "checked_in"
 
 
class Attendee:
    def __init__(self, attendee_id, name):
        self.id = attendee_id
        self.name = name
        self.status = CheckInStatus.NOT_CHECKED_IN
 
 
# In-memory store for the prototype
attendees = {}
pending_jobs = {}          # print_job_id -> attendee_id, so the webhook knows who to update
lock = threading.Lock()    # a scan and a webhook callback can race each other
 
 
def seed_attendees():
    for aid, name in [("A1", "Grace Otieno"), ("A2", "Kevin Mwangi"), ("A3", "Amina Yusuf")]:
        attendees[aid] = Attendee(aid, name)
 
 
seed_attendees()
 
 
# ---------------------------------------------------------------------------
# DEPRECATED -- pre-pivot synchronous flow (Day 3 spec).
# Kept only so the Scope Delta doc has something concrete to diff against.
# Nothing below calls this anymore.
# ---------------------------------------------------------------------------
def deprecated_sync_print(attendee_id):
    """OLD FLOW. Vendor retired this endpoint at the pivot -- do not use."""
    raise NotImplementedError("Vendor's synchronous print API was retired at the pivot.")
 
 
# ---------------------------------------------------------------------------
# NEW -- async flow: publish to the vendor's queue, vendor calls us back.
# ---------------------------------------------------------------------------
def publish_print_request(attendee_id):
    """
    Stand-in for publishing onto the vendor's message queue, e.g.
    `queue_client.send_message(...)` against SQS/RabbitMQ in production.
 
    A background thread plays the part of "vendor prints the badge and
    calls our webhook", so the pivot is runnable without a real vendor.
    """
    job_id = str(uuid.uuid4())
    pending_jobs[job_id] = attendee_id
 
    def vendor_processing():
        time.sleep(2)

    for attempt in range(3):

        try:
            response = requests.post(
                "http://localhost:5000/webhook/print-complete",
                json={
                    "job_id": job_id,
                    "status": "success"
                },
                timeout=5,
            )

            if response.status_code == 200:
                print("Webhook sent successfully")
                return

        except requests.RequestException as error:
            print("Webhook failed:", error)

        delay = 2 ** attempt

        print(f"Retrying in {delay} seconds...")
        time.sleep(delay)

    print("Webhook failed after 3 attempts")
 
    threading.Thread(target=vendor_processing, daemon=True).start()
    return job_id
 
 
@app.route("/scan", methods=["POST"])
def scan_qr():
    """Staff scans an attendee's QR code."""
    attendee_id = request.json["attendee_id"]
    attendee = attendees.get(attendee_id)
    if not attendee:
        return jsonify({"error": "unknown attendee"}), 404
 
    with lock:
        # Duplicate-scan protection: already pending or already checked in
        # -> don't queue a second print job.
        if attendee.status in (CheckInStatus.PRINT_PENDING, CheckInStatus.CHECKED_IN):
            return jsonify({
                "attendee": attendee.name,
                "status": attendee.status.value,
                "message": "Already checked in or printing -- no duplicate badge queued.",
            }), 200
 
        publish_print_request(attendee_id)
        attendee.status = CheckInStatus.PRINT_PENDING
 
    return jsonify({"attendee": attendee.name, "status": attendee.status.value}), 202
 
 
@app.route("/webhook/print-complete", methods=["POST"])
def print_complete_webhook():
    """Vendor calls this once the badge has actually printed."""
    job_id = request.json["job_id"]
 
    with lock:
        attendee_id = pending_jobs.pop(job_id, None)
        if attendee_id is None:
            # Unknown or already-resolved job (e.g. webhook fired twice,
            # or arrived out of order after we already handled it).
            # Idempotent no-op, not an error.
            return jsonify({"ignored": True}), 200
 
        attendee = attendees[attendee_id]
        # Only PENDING -> CHECKED_IN. Guards against a stray duplicate
        # callback re-confirming an already-checked-in attendee.
        if attendee.status == CheckInStatus.PRINT_PENDING:
            attendee.status = CheckInStatus.CHECKED_IN
 
    return jsonify({"attendee": attendee.name, "status": attendee.status.value}), 200
 
 
@app.route("/status/<attendee_id>", methods=["GET"])
def get_status(attendee_id):
    attendee = attendees.get(attendee_id)
    if not attendee:
        return jsonify({"error": "unknown attendee"}), 404
    return jsonify({"attendee": attendee.name, "status": attendee.status.value})

if __name__ == "__main__":
    app.run(debug=True)