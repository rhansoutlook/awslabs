resource "aws_security_group" "ec2" {
  name        = "${var.project_name}-ec2-sg"
  description = "SG for the EC2 test client. No inbound rules needed since we connect via SSM."
  vpc_id      = aws_vpc.main.id

  egress {
    description = "Allow all outbound HTTPS (Bedrock public endpoint, SSM, VPC endpoint)"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-ec2-sg"
  }
}

resource "aws_security_group" "vpc_endpoint" {
  count = var.enable_privatelink ? 1 : 0

  name        = "${var.project_name}-endpoint-sg"
  description = "SG for the Bedrock interface endpoint. Allows HTTPS only from the EC2 test client SG."
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "Allow HTTPS from the EC2 test client"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [aws_security_group.ec2.id]
  }

  tags = {
    Name = "${var.project_name}-endpoint-sg"
  }
}
