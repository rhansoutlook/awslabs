output "instance_id" {
  description = "EC2 instance ID - use with SSM Session Manager to connect"
  value       = aws_instance.test_client.id
}

output "instance_public_ip" {
  description = "Public IP of the test client (only relevant in the 'before' state)"
  value       = aws_instance.test_client.public_ip
}

output "bedrock_endpoint_dns" {
  description = "Private DNS entries for the Bedrock interface endpoint, when created"
  value = var.enable_privatelink ? aws_vpc_endpoint.bedrock_runtime[0].dns_entry[0].dns_name : "PrivateLink not enabled - set enable_privatelink = true and re-apply"
}

output "bedrock_endpoint_id" {
  description = "VPC endpoint ID, when created"
  value       = var.enable_privatelink ? aws_vpc_endpoint.bedrock_runtime[0].id : "PrivateLink not enabled"
}
