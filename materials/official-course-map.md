# AWS Security in Depth: course map

Exam: SCS-C03 guide, read 2026-12-26. Outline approved 2026-12-26: 60-minute live incident in session 6, lab without GuardDuty.
Case: Brackenhall Clinics, constructed. The key of nightly-print is stolen on 20 July 2026: key 02:10 to 09:00, borrowed login 02:25 to 14:25, and a new user.

| Session | Exam domain | Status |
|---|---|---|
| 1 What could that key reach? | 4 | Built |
| 2 Would you have noticed? | 1 | Built |
| 3 The key to the letters | 5 | Built |
| 4 In, across and out | 3 | Built |
| 5 One rule for every account | 6 | Built |
| 6 The key is out | 2 | Built |
| AWS lab, after session 6 | all | Built |

## Session 1 notes
- Confirmed on AWS's pages 2026-12-26: a role trust policy must always say yes. Same account: trust in the account needs an identity Allow, a user named in the trust policy does not. A missing Allow in a boundary does not stop a user who is named, only a Deny does.
- A ROLE named by ARN is limited by its boundary. The drill data has no such case, and `may_borrow` does not handle it.
- PassRole has no CloudTrail event. GetCallerIdentity needs no permission. Role chaining: 1 hour at most. Last accessed: at least 400 days for services.
- The drill knows two doors: borrow a role, change the code of a function. No conditions, session policies or SCPs.
- Stretch: without the boundary, letters-test leads to admin (checked).
- letters-reader stays open after changes B and D, because the nightly job needs it. The page says so.
- Nothing was run on AWS. The drill is untimed.

## Sessions 2 to 6 and the lab (built 2026-12-26)
- Overlap in the story: sessions 2 and 6 use one event list, made by `materials/make_events.py` (seed 9). Session 3 plays in September 2026, session 6 goes back to 20 July, 09:00.
- S2: a file with its own KMS key leaves a `Decrypt` event with the file's ARN in the free history. With an S3 Bucket Key the events are fewer and name the bucket.
- S3: a key policy that names only a deleted user makes the key unmanageable (AWS Support). KMS keeps all old key material after a rotation.
- S4: WAF alone does not see wrong passwords. ATP response inspection works only with CloudFront. Rate limit from 10, window 1, 2, 5 or 10 minutes.
- S5: the exception list of the SCP is short on purpose. AWS Control Tower's own list is much longer.
- S6: the drill's order goes by `since`. The page says that several people should act at the same time.
- Lab: checked with cfn-lint, botocore's request models and moto with simulated refusals. NOT run on a real account, not timed. GuardDuty is an optional extra.
- Closed to new customers but still in the exam guide: CloudTrail Lake (2026-05-31), Audit Manager (2026-04-30).
- Not covered or only named: CloudHSM, certificates, Macie, Detective, Security Lake, hybrid networks, Verified Access, Cognito in depth, Firewall Manager, StackSets, disk and memory forensics.
- Re-verify prices and service availability before delivery.
