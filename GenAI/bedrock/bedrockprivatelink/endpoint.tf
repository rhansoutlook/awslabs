data "aws_iam_policy_document" "bedrock_endpoint_policy" {
  count = var.enable_privatelink ? 1 : 0

  statement {
    sid       = "AllowInvokeSpecificModel"
    effect    = "Allow"
    actions   = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"]
    resources = ["arn:aws:bedrock:${var.region}::foundation-model/${var.bedrock_model_id}"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }
  }
}

resource "aws_vpc_endpoint" "bedrock_runtime" {
  count = var.enable_privatelink ? 1 : 0

  vpc_id              = aws_vpc.main.id
  service_name        = "com.amazonaws.${var.region}.bedrock-runtime"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = [aws_subnet.public.id]
  security_group_ids  = [aws_security_group.vpc_endpoint[0].id]
  private_dns_enabled = true
  policy              = data.aws_iam_policy_document.bedrock_endpoint_policy[0].json

  tags = {
    Name = "${var.project_name}-bedrock-runtime-endpoint"
  }
}
