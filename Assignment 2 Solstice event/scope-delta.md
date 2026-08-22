## Scope Delta Analysis — Solstice Events Co.

# What Changed

The printer vendor stopped supporting the synchronous API.
The kiosk must now:
Scan → Send print request → Show Pending → Receive webhook → Show Checked In

# Dropped

Synchronous printer call.
Showing "Checked In" immediately after scanning.

# Modified

Check-in now has three states:
NOT_CHECKED_IN
PRINT_PENDING
CHECKED_IN
Duplicate scans are blocked when an attendee is pending or already checked in.
Printing is now asynchronous instead of waiting for an immediate response.

# Added

publish_print_request() to simulate sending a print request to the vendor's queue.
/webhook/print-complete to receive the printer's confirmation.
Unique job IDs to match print jobs with attendees.
Protection against duplicate or out-of-order webhook calls.
Retry/backoff for temporary webhook failures.

# Testing

Three attendees were used:
A1
A2
A3
The system was tested for:
Three successful check-ins.
Duplicate scan of A1.
Webhook confirmations arriving in a different order.
Expected result:
A1 → Checked In
A2 → Checked In
A3 → Checked In
A1 scanned again → No second badge

# Trade-offs

Latency: The attendee stays Pending until printing is confirmed.
Complexity: The system must track print jobs and webhook responses.
Reliability: Retry/backoff helps with temporary failures but adds extra waiting time.