# AWS dans le codespace (sans clé longue durée)

## Une seule fois
1. Dans la console AWS : **IAM Identity Center** activé, un utilisateur pour toi avec un ensemble d'autorisations (AdministratorAccess pour la phase de construction, à resserrer plus tard).
2. **AWS Budgets** : budget mensuel de 5 $ avec alerte e-mail à 80 % et 100 %. À créer avant toute ressource.
3. Dans le codespace :
   ```bash
   aws configure sso --use-device-code
   # SSO session name : foundry · start URL : celle d'Identity Center · région SSO : celle d'Identity Center
   # profil : foundry · région par défaut : eu-west-3 · sortie : json
   ```
   Le profil est conservé dans `~/.aws/config` tant que le codespace existe.

## À chaque session
```bash
aws sso login --use-device-code   # ouvre un lien + code à valider dans ton navigateur
make whoami                        # doit afficher ton compte
```
`AWS_PROFILE=foundry` et `AWS_REGION=eu-west-3` sont déjà définis par le devcontainer.

## Interdits
- Pas de clé d'accès IAM (`aws iam create-access-key` est bloqué pour Claude).
- Pas de secret AWS dans les secrets Codespaces ni dans le dépôt.
- La CI n'utilise que l'OIDC GitHub (rôle créé le jour 3).
