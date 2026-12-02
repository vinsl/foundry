resource "aws_s3_bucket" "bricks" {
  bucket        = "foundry-bricks-vinsl"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "bricks" {
  bucket                  = aws_s3_bucket.bricks.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_lifecycle_configuration" "bricks" {
  bucket = aws_s3_bucket.bricks.id
  rule {
    id     = "expire"
    status = "Enabled"
    filter {}
    expiration { days = 30 }
  }
}