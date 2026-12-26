# Minute 0: the brief

From: Dana Whitlock, IT, Brackenhall Clinics. Time: 09:00, Monday 20 July 2026

The print company called. They found our access key for the letter printer in a file on the internet. Somebody
copied it in the night. I have just switched off the key AKIA-PRINT.

I made a file from our free event history: events-1.csv. For each call, I added what it opened, and when that ends
by itself.

What we know about our systems:

- nightly-print is the user of the letter printer. It prints at 01:00.
- letters-new-clinic is a function. It runs every hour, at 35 minutes past the hour. If a new clinic opens, it makes
  a user for it. No clinic opens this month.
- We have never switched on the log of file reads.

Is it over now? Please tell me what is still open, and what I should do first. Please do not delete anything before
you have saved a copy: we may need it later.
