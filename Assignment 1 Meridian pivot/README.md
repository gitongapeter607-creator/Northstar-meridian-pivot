# Retry and Backoff prototype
## Objectives

Build a small python prototype demonstrating the retry and backoff behaviour when an operation temporarily fails.

## How it works

The prototype simulates an unreliable operation.
When the operation fails, the program retries it after an increasing delay.

### Backoff strategy

1 second
2 seconds
4 seconds
8 seconds
