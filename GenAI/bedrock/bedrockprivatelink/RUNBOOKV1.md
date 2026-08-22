# Bedrock PrivateLink Demo — Runbook

## 1. Confirm deployer role session is active

```bash
aws sts get-caller-identity
```
If expired, re-run your assume-role script before continuing.

## 2. Terraform plan and apply

From inside `bedrockprivatelink/`:

```bash
terraform plan
terraform apply
```

- `enable_privatelink = false` in `terraform.tfvars` → "before" state (no VPC endpoint)
- `enable_privatelink = true` → "after" state (VPC endpoint created)
- Switching between states does NOT require `terraform destroy` — just edit the value in `terraform.tfvars` and re-run `plan`/`apply`. Only the endpoint + its security group are added or removed; everything else stays untouched.

After apply, note the printed outputs — specifically `instance_id`.

## 3. Connect to the instance (SSM)

```bash
aws ssm start-session --target <instance_id> --region us-east-1
```

**First time only** — install the Session Manager plugin on your local machine if you get `SessionManagerPlugin is not found`:

```bash
curl "https://s3.amazonaws.com/session-manager-downloads/plugin/latest/ubuntu_64bit/session-manager-plugin.deb" -o "session-manager-plugin.deb"
sudo dpkg -i session-manager-plugin.deb
session-manager-plugin   # verify — should print a version string
rm session-manager-plugin.deb
```

## 4. Run the test, inside the session

**First time only** — install `dig`:
```bash
sudo dnf install -y bind-utils
```

Then, every time:
```bash
dig +short bedrock-runtime.us-east-1.amazonaws.com
```

- **Before** (`enable_privatelink = false`): returns multiple public AWS IPs (typically ~8) — AWS's public front-end nodes for the service, spread out for redundancy
- **After** (`enable_privatelink = true`): returns exactly one private IP in `10.42.x.x` (your VPC CIDR) — the endpoint's single ENI in the one subnet it's deployed into

## 5. Exit the session

Type `exit` (not Ctrl+C) — lets the plugin cleanly call `TerminateSession` on the way out.

## 6. Tear down when done

```bash
terraform destroy
```

## Reference: instance role name (must match exactly in deployer policy)

`bedrock-privatelink-poc-ec2-role`
