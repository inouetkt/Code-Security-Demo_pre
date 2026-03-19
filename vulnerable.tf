# 1. S3 Bucket - Public Access, No Encryption, No Versioning
resource "aws_s3_bucket" "data" {
  bucket = "my-app-data-bucket"
}

resource "aws_s3_bucket_acl" "data" {
  bucket = aws_s3_bucket.data.id
  acl    = "public-read-write"
}

# 2. Security Group - Overly Permissive Ingress
resource "aws_security_group" "web" {
  name = "web-sg"

  ingress {
    from_port   = 0
    to_port     = 65535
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

# 3. RDS - Public, No Encryption, Weak Password
resource "aws_db_instance" "main" {
  engine               = "mysql"
  instance_class       = "db.t3.micro"
  allocated_storage    = 20
  username             = "admin"
  password             = "password123"
  publicly_accessible  = true
  storage_encrypted    = false
  skip_final_snapshot  = true
}

# 4. IAM Policy - Wildcard Permissions
resource "aws_iam_policy" "admin" {
  name = "overly-permissive-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"
    }]
  })
}

# 5. EC2 - No IMDSv2, Unencrypted Volume
resource "aws_instance" "app" {
  ami           = "ami-0abcdef1234567890"
  instance_type = "t3.micro"
  subnet_id     = "subnet-12345"

  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "optional"
  }

  root_block_device {
    encrypted = false
  }
}

# 6. CloudTrail - No Log Validation, No Encryption
resource "aws_cloudtrail" "main" {
  name                       = "app-trail"
  s3_bucket_name             = aws_s3_bucket.data.id
  enable_log_file_validation = false
}

# 7. EBS Volume - Unencrypted
resource "aws_ebs_volume" "data" {
  availability_zone = "ap-northeast-1a"
  size              = 100
  encrypted         = false
}

# 8. Lambda - Hardcoded Secrets in Environment
resource "aws_lambda_function" "api" {
  function_name = "api-handler"
  role          = "arn:aws:iam::123456789012:role/lambda-role"
  handler       = "index.handler"
  runtime       = "nodejs18.x"
  filename      = "lambda.zip"

  environment {
    variables = {
      DB_PASSWORD = "SuperSecret123!"
      API_KEY     = "sk-proj-abcdef1234567890abcdef"
    }
  }
}
