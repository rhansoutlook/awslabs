# 01 — Human-in-the-loop accounts-payable workflow (AWS Step Functions + Amazon Bedrock)

My rebuild, in my own AWS account, of the AWS Skill Builder lab **"Build a Human-in-the-Loop Agentic Workflow"**: AP invoice exceptions routed by a Step Functions state machine, with Amazon Nova Lite (behind a Bedrock guardrail) as an advisory classifier and human approval via task tokens.

Result: all four `verify_lab.py` checks passed (December 2026).

## What is in this folder

| Path | Contents |
|---|---|
| `documents/HITL-Lab-Complete-Guide.md` | Full write-up: scenario, workflow, tier logic, console rebuild guide, command reference, tests, issues and fixes (including a prompt fix), artifact inventory, teardown |
| `documents/hitl-workflow.png` / `.svg` | The 20-state workflow as a flowchart |
| `iam/` | Trust and permission policies for the three IAM roles I created (Lambda, state machine, local tools) |
| `hitl-lab.env.example` | Template for the environment variables the lab's tools read |

## What is not in this folder

The lab's own code and data (Lambda functions, workflow definitions, tools, worksheet, seed data) belong to AWS Skill Builder and are not published here. To run the lab, take it on AWS Skill Builder; the guide describes how I rebuilt and extended it.

## Placeholders

Account-specific values are replaced with placeholders:

| Placeholder | Meaning |
|---|---|
| `${account_id}` / `<account_id>` | Your 12-digit AWS account ID |
| `${guardrail_id}` / `<guardrail_id>` | ID of the Bedrock guardrail you create |
| `${source_user}` | IAM user allowed to assume the tools role |

Region used throughout: `us-east-1`.
