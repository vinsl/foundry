# À copier dans infra/iam.tf. Un seul rôle d'exécution pour les 3 fonctions.

# TODO : rôle assumable par le service Lambda uniquement
# TODO : politique en ligne, moindre privilège (data "aws_iam_policy_document") :
#   - lire les objets sources/* et bricks/* du bucket ; lister le bucket
#   - écrire les objets bricks/*
#   - lire le paramètre SSM /foundry/github-token
#   - créer des flux et écrire des logs, dans les groupes des 3 fonctions seulement
data "aws_caller_identity" "current" {}

resource "aws_iam_role" "worker" {
  name = "foundry-lambda-execution"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "Lambda_execution" {
  name = "foundry-lambda-execution"
  role = aws_iam_role.worker.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "s3:ListBucket"
        Resource = aws_s3_bucket.bricks.arn
      },
      {
        Effect = "Allow"
        Action = "s3:GetObject"
        Resource = [
          "${aws_s3_bucket.bricks.arn}/sources/*",
          "${aws_s3_bucket.bricks.arn}/bricks/*"
        ]
      },
      {
        Effect   = "Allow"
        Action   = "s3:PutObject"
        Resource = "${aws_s3_bucket.bricks.arn}/bricks/*"
      },
      {
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = [for g in aws_cloudwatch_log_group.worker : "${g.arn}:*"]
      },
      {
        Action = [
          "ssm:GetParameter"
        ]
        Effect   = "Allow"
        Resource = "arn:aws:ssm:eu-west-3:${data.aws_caller_identity.current.account_id}:parameter/foundry/github-token"
      }
    ]
  })
}