variable "region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Prefix used for naming and tagging every resource in this POC"
  type        = string
  default     = "bedrock-privatelink-poc"
}

variable "enable_privatelink" {
  description = "Set to true to create the Bedrock VPC interface endpoint (the 'after' state). Set to false for the 'before' state."
  type        = bool
  default     = false
}

variable "vpc_cidr" {
  description = "CIDR block for the demo VPC"
  type        = string
  default     = "10.42.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the single public subnet (holds the EC2 instance and, when enabled, the VPC endpoint)"
  type        = string
  default     = "10.42.1.0/24"
}

variable "instance_type" {
  description = "EC2 instance type for the test client"
  type        = string
  default     = "t3.micro"
}

variable "bedrock_model_id" {
  description = "Bedrock model ID used for the InvokeModel test call and the VPC endpoint resource policy"
  type        = string
  default     = "amazon.nova-micro-v1:0"
}

variable "ssh_key_name" {
  description = "Optional EC2 key pair name. Leave null since we're connecting via SSM Session Manager, not SSH."
  type        = string
  default     = null
}
