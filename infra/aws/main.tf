terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-north-1"
  default_tags {
    tags = { project = "mini-games" }
  }
}

variable "my_ip" {
  description = "Your public IP in CIDR form, e.g. 1.2.3.4/32: the only address allowed to SSH and use kubectl"
  type        = string
}

# Ubuntu 24.04, the newest official image from Canonical (owner ID 099720109477)
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}

resource "aws_key_pair" "me" {
  key_name   = "ilias"
  public_key = file(pathexpand("~/.ssh/id_ed25519.pub"))
}

resource "aws_security_group" "k3s" {
  name        = "mini-games-k3s"
  description = "SSH and kubectl from my IP; HTTP and HTTPS from anywhere"

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }
  ingress {
    description = "Kubernetes API"
    from_port   = 6443
    to_port     = 6443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "HTTP (Lets Encrypt check + redirect)"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "k3s" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "m7i-flex.large"     # 2 vCPU, 8 GB; free-tier eligible for new accounts
  key_name               = aws_key_pair.me.key_name
  vpc_security_group_ids = [aws_security_group.k3s.id]

  root_block_device {
    volume_type = "gp3"
    volume_size = 30
  }

  metadata_options {
    http_tokens = "required"                     # IMDSv2 only
  }

  tags = { Name = "mini-games-k3s" }
  lifecycle { ignore_changes = [ami] }
}

resource "aws_eip" "k3s" {
  instance = aws_instance.k3s.id
}

output "public_ip" {
  value = aws_eip.k3s.public_ip
}