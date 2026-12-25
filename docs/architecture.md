# Architecture

1. GitHub Actions runs Python unit tests and creates a ZIP artifact for the Lambda function.
2. The VPC is divided into a public subnet and a private subnet. The public EC2 instance is a bastion; SSH is allowed only when `admin_cidr` is explicitly configured. The private EC2 instance accepts SSH only from the bastion security group.
3. The S3 bucket blocks public access, enables versioning, and applies SSE-S3 encryption.
4. An S3 ObjectCreated event invokes the Python Lambda function. Lambda checks file size, extension, and basic content signatures/encoding before logging the validation result.
5. CloudWatch Logs stores Lambda execution logs.

The private subnet intentionally has no NAT route in this starter configuration. The private EC2 instance therefore has no outbound internet access. Add a NAT Gateway or VPC endpoints only if your use case requires them; NAT Gateways can incur ongoing charges.
