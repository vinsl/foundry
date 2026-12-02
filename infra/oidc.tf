# TODO : fournisseur OIDC "https://token.actions.githubusercontent.com", audience "sts.amazonaws.com"
# TODO : rôle "foundry-ci", assumable par sts:AssumeRoleWithWebIdentity, avec deux conditions
#        StringEquals :
#          aud = sts.amazonaws.com
#          sub = repo:vinsl@84448605/foundry@1474159420:ref:refs/heads/main
#        (sujet « immuable » de GitHub : les identifiants font partie du nom)
# TODO : politique en ligne, moindre privilège :
#   - invoquer les 3 fonctions ; mettre à jour leur code ; lire leur configuration
#   - écrire sources/* ; lire sources/* et bricks/* ; lister le bucket des briques
#   - ECR : jeton d'authentification (ressource "*") ; pousser et lire dans le seul dépôt foundry-worker
# TODO : output avec l'ARN du rôle (il servira à build.yml)
resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

resource "aws_iam_role" "foundry_ci" {
  name = "foundry-ci"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = aws_iam_openid_connect_provider.github.arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
            "token.actions.githubusercontent.com:sub" = "repo:vinsl@84448605/foundry@1474159420:ref:refs/heads/main"
          }
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "foundry_ci" {
  name = "foundry-ci"
  role = aws_iam_role.foundry_ci.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["lambda:InvokeFunction", "lambda:UpdateFunctionCode", "lambda:GetFunction", "lambda:GetFunctionConfiguration"]
        Resource = [for f in aws_lambda_function.worker : f.arn]
      },
      {
        Effect   = "Allow"
        Action   = "s3:ListBucket"
        Resource = aws_s3_bucket.bricks.arn
      },
      {
        Effect   = "Allow"
        Action   = "s3:GetObject"
        Resource = ["${aws_s3_bucket.bricks.arn}/sources/*", "${aws_s3_bucket.bricks.arn}/bricks/*"]
      },
      {
        Effect   = "Allow"
        Action   = "s3:PutObject"
        Resource = "${aws_s3_bucket.bricks.arn}/sources/*"
      },
      {
        Effect   = "Allow"
        Action   = "ecr:GetAuthorizationToken"
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart",
          "ecr:CompleteLayerUpload", "ecr:PutImage", "ecr:BatchGetImage",
          "ecr:GetDownloadUrlForLayer", "ecr:DescribeImages"
        ]
        Resource = aws_ecr_repository.this.arn
      }
    ]
  })
}

output "foundry_ci_role_arn" {
  value = aws_iam_role.foundry_ci.arn
}

