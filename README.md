<!-- learn-with-phoebe hub banner -->
> ### 📚 Part of [**Learn with Phoebe**](https://phoebefu6.github.io/learn-with-phoebe/)
> The shelf of 267 free, hands-on courses on AI, data, and the craft around them. **[Browse every course ↗](https://phoebefu6.github.io/learn-with-phoebe/)**
<!-- /learn-with-phoebe hub banner -->

# AWS Security in Depth with Phoebe

Six sessions and one AWS lab about one stolen key: what it reaches, who notices, two locks on every file, limits for many accounts, and
the first hour of an incident. A Python drill in each session. By Phoebe Fu.

- `index.html` - landing page and knowledge map
- `courses/01..06` - the sessions; session 6 has a 60-minute live incident
- `courses/aws-lab.html` - the lab guide, after session 6
- `starter/session-01..06` - the drills: `drill.py` to fill in, `test_drill.py`, `solution.py` and data. Standard library only
- `lab/` - a CloudFormation template and one program for all steps. It needs only Python 3 and the AWS CLI

Run a drill: `cd starter/session-01 && python3 -m unittest -v`. Run the tests against the worked answer:
`DRILL=solution python3 -m unittest -v`.

Brackenhall Clinics is constructed for teaching. All events, keys and accounts are invented, and nothing here is legal advice. AWS
facts were read on AWS's own pages in December 2026 and change often. The lab creates resources in your AWS account and probably costs
less than $1: read the files in `lab/` first, use only your own test account, and remove everything when you finish. The lab was tested
with a stand-in for AWS and has not been run on a real AWS account yet. This is not an AWS product.
