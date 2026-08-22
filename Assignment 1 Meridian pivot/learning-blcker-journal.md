## Learning and the blocker journal
Technology: Retry/Backoff
Language: Python

# Objective
I wanted to learn how retry and backoff worksand create a smallLearning & Blocker Journal

# What I Learned

I learned that retry allows a program to try an operation again after it fails. Backoff adds a waiting time before trying again. With exponential backoff, the waiting time increases after each failure.

Example:

1 second → 2 seconds → 4 seconds

# What I Built

I created a Python prototype that:

Attempts an operation.
Detects when it fails.
Retries the operation.
Waits between attempts.
Increases the waiting time.
Stops after the maximum number of retries.
# Problem I Faced

I had to understand how to make the program retry after an error and how to increase the waiting time.

# How I Solved It

I used Python try/except, a loop, and a backoff calculation to control the retries and waiting time.

# Testing

I tested the program by making the operation fail and checking that it retried and increased the waiting time.

Result: The retry/backoff prototype worked as expected.

# Time

Expected: ___ hours
Actual: ___ hours

# What I Learned

I learned how retry and exponential backoff can help a program handle temporary failures without immediately stopping.