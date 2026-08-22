# Optional Upgrade — Live Bedrock Call Showing the Network Path

Adds a real `InvokeModel` call on top of the existing `dig` test. The script detects
its own DNS resolution at runtime and asks the model to acknowledge which path
(public internet or private VPC endpoint) the request took — same script, no
changes needed between the "before" and "after" states.

## How it works

- `socket.gethostbyname()` resolves `bedrock-runtime.us-east-1.amazonaws.com` using
  the instance's own DNS resolver — the same resolver `dig` uses, so it returns the
  same IP `dig` would show.
- That resolved IP is used to build a short sentence, which becomes the prompt sent
  to Bedrock.
- Bedrock does not verify this claim — it has no visibility into network paths. It's
  just told a fact in the prompt and writes an acknowledgement of it. The real proof
  is the DNS resolution itself; the model call is a demo flourish on top.

## Requirements

None beyond what the base lab already sets up — AL2023 ships with Python 3 and
`boto3` pre-installed, and the EC2 instance role already has `bedrock:InvokeModel`
permission from `ec2.tf`.

## Instructions

1. Connect to the instance:
   ```bash
   aws ssm start-session --target <instance_id> --region us-east-1
   ```

2. Create the script:
   ```bash
   cat > test_bedrock.py << 'EOF'
   import socket, boto3, json

   resolved_ip = socket.gethostbyname("bedrock-runtime.us-east-1.amazonaws.com")
   is_private = resolved_ip.startswith("10.42.")

   path_description = (
       f"a private VPC endpoint at {resolved_ip}" if is_private
       else f"the public internet at {resolved_ip}"
   )

   client = boto3.client("bedrock-runtime", region_name="us-east-1")
   response = client.invoke_model(
       modelId="amazon.nova-micro-v1:0",
       body=json.dumps({
           "messages": [{"role": "user", "content": [{"text":
               f"This request just reached you via {path_description}. "
               f"Write a one-sentence acknowledgement of that fact."
           }]}]
       })
   )
   print(json.loads(response["body"].read()))
   EOF
   ```

3. Run it:
   ```bash
   python3 test_bedrock.py
   ```

4. Run it once in each state, same as the `dig` test:
   - `enable_privatelink = false` → response references a public IP
   - `enable_privatelink = true` → response references a private `10.42.x.x` IP

No changes to the script are needed between runs — only `terraform.tfvars` and a
`terraform apply` in between.
