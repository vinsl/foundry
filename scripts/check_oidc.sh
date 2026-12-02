#!/usr/bin/env bash
# Valide l'exercice « OIDC, rôle CI, SSM, alarmes » (jour 3). Lecture seule côté AWS.
set -euo pipefail

export AWS_REGION=eu-west-3
fail() { echo "KO : $1" >&2; exit 1; }
SUB='repo:vinsl@84448605/foundry@1474159420:ref:refs/heads/main'

account=$(aws sts get-caller-identity --query Account --output text) \
    || fail "session AWS expirée : aws sso login --use-device-code"
role="arn:aws:iam::$account:role/foundry-ci"
fn="arn:aws:lambda:eu-west-3:$account:function:foundry-s"

aws iam get-open-id-connect-provider --open-id-connect-provider-arn \
    "arn:aws:iam::$account:oidc-provider/token.actions.githubusercontent.com" >/dev/null \
    || fail "fournisseur OIDC GitHub absent"

trust=$(aws iam get-role --role-name foundry-ci --query Role.AssumeRolePolicyDocument --output json) \
    || fail "rôle foundry-ci absent"
grep -qF "\"$SUB\"" <<<"$trust" || fail "confiance : sub attendu absent ($SUB)"
grep -q 'sts.amazonaws.com' <<<"$trust" || fail "confiance : condition aud absente"
grep -q 'StringLike' <<<"$trust" && fail "confiance : pas de StringLike, StringEquals suffit"

decision() {
    aws iam simulate-principal-policy --policy-source-arn "$role" --action-names "$1" \
        --resource-arns "$2" --query 'EvaluationResults[0].EvalDecision' --output text
}
[ "$(decision lambda:InvokeFunction "$fn")" = allowed ] || fail "la CI ne peut pas invoquer foundry-s"
[ "$(decision s3:PutObject arn:aws:s3:::foundry-bricks-vinsl/sources/x)" = allowed ] \
    || fail "la CI ne peut pas écrire sources/*"
[ "$(decision iam:CreateUser "arn:aws:iam::$account:user/x")" != allowed ] || fail "rôle CI trop large (IAM)"
[ "$(decision lambda:InvokeFunction "arn:aws:lambda:eu-west-3:$account:function:autre")" != allowed ] \
    || fail "rôle CI trop large (toutes les fonctions)"

[ "$(aws ssm get-parameter --name /foundry/github-token --query Parameter.Type --output text)" = SecureString ] \
    || fail "paramètre SSM /foundry/github-token absent ou non chiffré"

n=$(aws cloudwatch describe-alarms --alarm-name-prefix foundry- --query 'length(MetricAlarms)' --output text)
[ "$n" -eq 3 ] || fail "$n alarme(s) foundry-*, 3 attendues"

echo "OK : OIDC, rôle CI restreint, jeton chiffré, alarmes"
