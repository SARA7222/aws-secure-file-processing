variable "aws_region" {

  description = "AWS deployment region"
  type        = string
  default     = "eu-north-1"
}
variable "project_name" {

  type    = string
  default = "secure-file-processing"
}
variable "vpc_cidr" {

  type    = string
  default = "10.0.0.0/16"
}
variable "public_subnet_cidr" {

  type    = string
  default = "10.0.1.0/24"
}
variable "private_subnet_cidr" {

  type    = string
  default = "10.0.2.0/24"
}
variable "instance_type" {

  type    = string
  default = "t3.micro"
}
variable "admin_cidr" {

  description = "Your public IPv4 CIDR for SSH to the bastion, e.g. 203.0.113.10/32. Leave empty to disable SSH ingress."
  type        = string
  default     = ""
}
variable "max_file_size" {

  description = "Maximum accepted upload size in bytes"
  type        = number
  default     = 5242880
}
