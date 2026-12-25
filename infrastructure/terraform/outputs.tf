output "bucket_name" {
  value = aws_s3_bucket.uploads.bucket
}
output "vpc_id" {
  value = aws_vpc.main.id
}
output "bastion_public_ip" {
  value = aws_instance.bastion.public_ip
}
output "private_instance_id" {
  value = aws_instance.private.id
}
output "lambda_function_name" {
  value = aws_lambda_function.processor.function_name
}
