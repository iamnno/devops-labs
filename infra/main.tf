terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}

provider "aws" { region = var.region }

variable "region"        { default = "eu-north-1" }
variable "instance_type" { default = "t3.micro" }
variable "public_key"    { default = "~/.ssh/devops-lab-key.pub" }
variable "image"         { default = "iamnno/devops-lab1:latest" }
variable "ssh_cidr"      { default = "0.0.0.0/0" }

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

resource "aws_key_pair" "lab" {
  key_name   = "devops-lab2-key"
  public_key = file(pathexpand(var.public_key))
}

resource "aws_security_group" "web" {
  name        = "devops-lab2-sg"
  description = "HTTP and SSH for lab"

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.ssh_cidr]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "web" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  key_name                    = aws_key_pair.lab.key_name
  vpc_security_group_ids      = [aws_security_group.web.id]
  user_data_replace_on_change = true
  user_data                   = <<-EOF
    #!/bin/bash
    set -eux
    curl -fsSL https://get.docker.com | sh
    usermod -aG docker ubuntu
    docker run -d --name web --restart unless-stopped -p 80:80 ${var.image}
    docker run -d --name watchtower --restart unless-stopped \
      -v /var/run/docker.sock:/var/run/docker.sock \
      nickfedor/watchtower --interval 30 --cleanup web
  EOF
  tags = { Name = "devops-lab2" }
}

output "public_ip"  { value = aws_instance.web.public_ip }
output "public_dns" { value = aws_instance.web.public_dns }
output "url"        { value = "http://${aws_instance.web.public_dns}" }
