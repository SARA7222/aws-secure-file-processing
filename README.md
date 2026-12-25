# AWS Secure File Processing | Cloud & DevOps

A learning project demonstrating segmented AWS networking, private S3 storage, event-driven file validation with AWS Lambda, IAM least privilege, CloudWatch logging, and a GitHub Actions CI pipeline.

## Architecture

See [`docs/architecture.md`](docs/architecture.md). The Terraform starter creates a VPC with public/private subnets, a restricted bastion and private EC2 instance, a private encrypted/versioned S3 bucket, a Lambda processor, least-privilege IAM permissions, and CloudWatch Logs.

## Repository structure

```text
lambda/                  Python Lambda handler
 tests/                  Pytest unit tests
 infrastructure/terraform/ AWS infrastructure
 .github/workflows/      GitHub Actions CI
 docs/                   Architecture notes
```

## Run tests locally

```bash
python -m pip install pytest boto3
pytest -q
```

## Build the Lambda ZIP

```bash
mkdir -p dist
cd lambda && zip -r ../dist/file_processor.zip handler.py
```

## Deploy with Terraform

Prerequisites: Terraform >= 1.5, AWS CLI credentials with permissions to create the listed resources, and an AWS account/region where the selected EC2 instance type is available.

```bash
cd infrastructure/terraform
terraform init
terraform fmt -recursive
terraform validate
```

Build the package from the repository root before applying:

```bash
mkdir -p dist
cd lambda && zip -r ../dist/file_processor.zip handler.py
cd ../infrastructure/terraform
terraform plan -out=tfplan
terraform apply tfplan
```

To allow SSH to the bastion, pass your own public IP as a single-host CIDR. SSH ingress is disabled by default:

```bash
terraform plan -var='admin_cidr=YOUR_PUBLIC_IP/32'
```

**Cost and safety:** EC2 instances, storage, Lambda, logs, and networking may incur AWS charges. This example deliberately omits a NAT Gateway to avoid its ongoing cost; the private EC2 instance has no outbound internet route. Review the plan, your account permissions, and regional pricing before applying. Do not commit credentials or Terraform state. Run `terraform destroy` when finished if you no longer need the resources; first back up any data you want to keep.

## File validation behavior

Allowed extensions: TXT, CSV, JSON, PDF, PNG, JPG/JPEG. The function checks UTF-8/JSON parsing or basic file signatures. It logs the result; it does not delete, quarantine, or modify uploaded objects.

## CI/CD scope

GitHub Actions currently implements **CI**: tests and ZIP artifact creation. Automated AWS deployment (**CD**) is intentionally not enabled. It should be added only after configuring a dedicated IAM role and GitHub OIDC trust policy with narrowly scoped permissions.

## Limitations / next improvements

- Add malware scanning and a quarantine bucket/prefix before treating uploads as trusted.
- Add idempotency and structured metrics/alarms for production workloads.
- Consider S3 lifecycle policies and KMS if customer-managed keys are required.
- Add VPC endpoints or a NAT design if private EC2 needs outbound AWS/API access.
- Add Terraform remote state with locking for team use.
