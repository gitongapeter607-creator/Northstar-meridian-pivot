import random
import time
 
 
# --- Simulated flaky warehouse API -----------------------------------
# Fails ~60% of the time to force retries to actually happen.
def fake_warehouse_api_call():
    time.sleep(0.1)  # simulate network latency
    if random.random() < 0.6:
        raise ConnectionError("Warehouse API timeout (simulated)")
    return {"sku": "WH-4821", "stock": 132}
 
 
# --- Retry with exponential backoff + jitter --------------------------
def fetch_with_retry(api_call_fn, max_retries=5, base_delay=0.5, max_delay=8.0):
    attempt = 0
 
    while True:
        attempt += 1
        try:
            print(f"[Attempt {attempt}] Calling warehouse API...")
            result = api_call_fn()
            print(f"[Attempt {attempt}] SUCCESS: {result}")
            return result
        except ConnectionError as err:
            print(f"[Attempt {attempt}] FAILED: {err}")
 
            if attempt >= max_retries:
                print(f"Max retries ({max_retries}) reached. Giving up.")
                raise RuntimeError(f"fetch_with_retry: exhausted {max_retries} attempts")
 
            # Exponential backoff: base_delay * 2^(attempt-1), capped at max_delay
            exponential_delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
 
            # Jitter: randomize between 50% and 100% of the computed delay
            jittered_delay = exponential_delay * (0.5 + random.random() * 0.5)
 
            print(f"Retrying in {round(jittered_delay * 1000)}ms...\n")
            time.sleep(jittered_delay)
 
 
# --- Run the prototype --------------------------------------------------
if __name__ == "__main__":
    try:
        stock = fetch_with_retry(fake_warehouse_api_call, max_retries=5, base_delay=0.5)
        print(f"\nFinal result: {stock}")
    except RuntimeError as err:
        print(f"\nFinal failure: {err}")