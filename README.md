# LogixPay – Plataforma DevSecOps en AWS (TI3062 – Unidad 4)
**Integrantes:** Lesly Pacheco, Martin Petron · TI3062 Gestión de la Seguridad de la Información

Estructura: `app/backend` (API Flask no-root), `app/frontend` (Nginx no-root), `infra/template.yaml` (CloudFormation),
`.github/workflows/devsecops.yml` (3 Security Gates + deploy).

## 1. Preparar GitHub
1. Crear repo en GitHub y subir esta carpeta (`git init`, `git add .`, `git commit`, `git push`). Repo **público** (así las imágenes de GHCR se pueden descargar sin credenciales desde EC2).
2. Tras el primer push a `main`, en *Packages* poner `logixpay-api` y `logixportal` como **Public**.
3. *Settings → Secrets and variables → Actions*:
   - Secrets: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN` (AWS Academy → *AWS Details → Show*; **expiran con cada sesión del lab**, hay que actualizarlos antes de cada deploy).
   - Variables: `EXISTING_INSTANCE_PROFILE` = `LabInstanceProfile` (Academy no permite crear roles IAM; si tu cuenta sí, déjala vacía y la plantilla crea el rol de mínimo privilegio) y `CREATE_TRAIL` = `true` (o `false` si CloudTrail ya existe/está bloqueado).

## 2. Desplegar
`git push` a `main` → corren Gitleaks → cfn-lint/Checkov → build + Trivy → deploy → smoke test.
Si el stack falla por IAM en Academy, revisar `CAPABILITY_IAM` y usar `ExistingInstanceProfile`.

## 3. Obtener credenciales de prueba (no están en el repo)
```bash
ARN=$(aws cloudformation describe-stacks --stack-name logixpay-stack --query "Stacks[0].Outputs[?OutputKey=='AdminSecretArn'].OutputValue" --output text)
aws secretsmanager get-secret-value --secret-id $ARN --query SecretString --output text
```

## 4. Pruebas del Paso 5 (guardar captura de cada una)
**Operación inicial (Paso 4):**
```bash
URL=http://<DNS-ALB>
curl -i $URL/ ; curl -i $URL/health ; curl -i $URL/api/v1/liquidaciones   # 401 esperado
TOKEN=$(curl -s -X POST $URL/api/v1/auth/login -H 'Content-Type: application/json' -d '{"username":"finlogix_admin","password":"<PASS>"}' | jq -r .access_token)
curl -i -H "Authorization: Bearer $TOKEN" $URL/api/v1/liquidaciones
```
**Prueba 1 – Shift-Left:** en una rama/PR, (a) agregar `AWS_SECRET="AKIAIOSFODNN7EXAMPLE..."` en cualquier archivo → falla Gitleaks; (b) agregar a `AlbSg` la regla `FromPort: 22, ToPort: 22, CidrIp: 0.0.0.0/0` → falla Checkov (CKV_AWS_24). Captura del job en rojo y de que `deploy` no corre.

**Prueba 2 – Failover Multi-AZ:** terminal 1: `while true; do curl -s $URL/health; echo; sleep 1; done` (se ve `node-a`/`node-b` alternando). Terminal 2: `aws ec2 stop-instances --instance-ids <NodeAId>`. El bucle debe seguir respondiendo solo con `node-b` (ver también *Target Groups → Targets* en estado `unhealthy`). Luego `start-instances`.

**Prueba 3 – Segmentación e IAM:**
```bash
curl -m 5 http://<NodeAPublicIp>:8080/health     # timeout: el SG solo acepta tráfico del ALB
# vía SSM Session Manager en un nodo:
aws s3 rb s3://<ArtifactBucketName> --force      # AccessDenied
aws iam attach-role-policy ...                   # AccessDenied
```
(Con `LabInstanceProfile` el rol es amplio y estas acciones podrían NO ser denegadas: documentarlo como hallazgo y contrastarlo con el rol de mínimo privilegio creado por la plantilla si tu cuenta lo permite.)

**Prueba 4 – CloudTrail:** *CloudTrail → Event history* o
`aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=CreateStack` y `...GetSecretValue`, `...StopInstances`.

## 5. Limpieza (cuida los créditos)
`aws cloudformation delete-stack --stack-name logixpay-stack` (vaciar antes los buckets versionados).
