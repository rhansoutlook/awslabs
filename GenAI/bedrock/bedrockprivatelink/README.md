# Bedrock PrivateLink POC

## 1. Purpose

A small proof-of-concept demonstrating how AWS PrivateLink (a VPC interface
endpoint) changes how an EC2 instance reaches Amazon Bedrock.

- **Before** (`enable_privatelink = false`): the instance reaches
  `bedrock-runtime` over the public internet, via an Internet Gateway.
- **After** (`enable_privatelink = true`): the same instance, same code,
  reaches `bedrock-runtime` through a private VPC endpoint — traffic never
  leaves the VPC.

The demo proves this by resolving `bedrock-runtime.us-east-1.amazonaws.com`
and comparing the IP returned in each state: multiple public IPs before, a
single private IP after.

## 2. Variables

Set in `terraform.tfvars` (copy `terraform.tfvars.example` to create it —
`terraform.tfvars` is gitignored and never committed):

| Variable | Purpose |
|---|---|
| `region` | AWS region to deploy into |
| `project_name` | Prefix used for naming/tagging all resources |
| `enable_privatelink` | `false` = "before" state, `true` = "after" state — the core toggle |
| `vpc_cidr` | CIDR block for the VPC |
| `public_subnet_cidr` | CIDR block for the single public subnet |
| `instance_type` | EC2 instance type for the test client |
| `bedrock_model_id` | Model used for the endpoint's resource policy |

## 3. Process — first-time setup

1. Create a deployer IAM role using the policy in `DeployerPolicy.txt`
   (fill in your own account ID in place of `<ACCOUNT_ID>`). This role is
   created manually, outside Terraform, since it's what Terraform itself
   needs to run.
2. Assume the deployer role (via your own script/method).
3. From this directory:
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

## 4. View outputs and get the instance ID

After `apply` completes, Terraform prints the outputs automatically. To
view them again later:
```bash
terraform output
```
Copy the `instance_id` value — you'll need it for the next step.

## 5. Connect via SSM

```bash
aws ssm start-session --target <instance_id> --region us-east-1
```

**First time only** — if you get `SessionManagerPlugin is not found`,
install the plugin locally:
```bash
curl "https://s3.amazonaws.com/session-manager-downloads/plugin/latest/ubuntu_64bit/session-manager-plugin.deb" -o "session-manager-plugin.deb"
sudo dpkg -i session-manager-plugin.deb
rm session-manager-plugin.deb
```

## 6. Run the test, inside the session

**First time only** — install `dig`:
```bash
sudo dnf install -y bind-utils
```

Then, every time:
```bash
dig +short bedrock-runtime.us-east-1.amazonaws.com
```

- **Before**: multiple public AWS IPs
- **After**: a single private IP in your VPC CIDR (e.g. `10.42.x.x`)

Type `exit` to leave the session cleanly.

## Switching between before/after

No `terraform destroy` needed. Edit `enable_privatelink` in
`terraform.tfvars`, then re-run `terraform plan` / `terraform apply` — only
the VPC endpoint and its security group are added or removed.

## Tear down

```bash
terraform destroy
```

## More detail

See `RUNBOOK.md` for the same steps with additional context, and
`RUNBOOK_UPGRADE_BEDROCK_CALL.md` for an optional extension that adds a
live Bedrock `InvokeModel` call on top of the `dig` test.
