locals {
  workers = { s = 512, m = 1769, l = 3008 } # nom => mémoire (Mo)
}

data "aws_ecr_image" "worker" {
  repository_name = aws_ecr_repository.this.name
  image_tag       = "latest"
}

resource "aws_cloudwatch_log_group" "worker" {
  for_each          = local.workers
  name              = "/aws/lambda/foundry-${each.key}"
  retention_in_days = 14
}

resource "aws_lambda_function" "worker" {
  for_each      = local.workers
  function_name = "foundry-${each.key}"
  role          = aws_iam_role.worker.arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.this.repository_url}@${data.aws_ecr_image.worker.image_digest}"
  memory_size   = each.value
  timeout       = 900

  environment {
    variables = {
      BRICKS_BUCKET      = aws_s3_bucket.bricks.bucket
      GITHUB_TOKEN_PARAM = "/foundry/github-token"
    }
  }

  depends_on = [aws_cloudwatch_log_group.worker]
}

