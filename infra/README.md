# Infrastruttura di matteoroxis.dev

Sito statico su **S3 privato + CloudFront**, con certificato ACM, DNS su Route 53 e header di sicurezza.
Regione: `eu-central-1` (Francoforte). Il certificato per CloudFront sta in `us-east-1`, come richiede AWS.

```
infra/
├── bootstrap/   una volta sola, dal PC: bucket per lo stato, OIDC GitHub, ruoli plan/deploy
└── site/        bucket del sito, CloudFront (OAC), ACM, record DNS, header di sicurezza
.github/workflows/
├── infra.yml    PR → terraform plan (ruolo read-only) · merge su main → terraform apply
└── deploy.yml   push su main → upload dei file pubblici su S3 + invalidazione CloudFront
```

GitHub Actions entra in AWS con **OIDC**: nessuna chiave AWS salvata nel repository.

- `plan` può essere assunto solo dalle pull request di questo repo, ed è in sola lettura.
- `deploy` può essere assunto solo da workflow su `main`. Gestisce lo stack `site` e carica i contenuti, ma non può toccare IAM.

## Passi da fare una volta sola

### 1. Registrare il dominio

Console AWS → Route 53 → *Registered domains* → registra `matteoroxis.dev`.
Route 53 crea anche la hosted zone, che lo stack `site` legge (non la crea).

### 2. Bootstrap (dal PC, con le credenziali dell'utente IAM)

```bash
cd infra/bootstrap
terraform init
terraform apply
```

Annota gli output: diventano le variabili del repository.

Poi sposta lo stato del bootstrap nel bucket appena creato: nel blocco `terraform {}` di `bootstrap/main.tf`
decommenta `backend "s3"`, metti il nome del bucket (`TF_STATE_BUCKET`) e lancia:

```bash
terraform init -migrate-state
```

Se l'account ha già un identity provider OIDC per GitHub, `apply` fallisce sul provider:
importalo con `terraform import aws_iam_openid_connect_provider.github <arn>`.

### 3. Variabili del repository GitHub

*Settings → Secrets and variables → Actions → Variables*:

| Variabile | Da dove |
|---|---|
| `AWS_REGION` | output del bootstrap |
| `TF_STATE_BUCKET` | output del bootstrap |
| `AWS_PLAN_ROLE_ARN` | output del bootstrap |
| `AWS_DEPLOY_ROLE_ARN` | output del bootstrap |
| `SITE_BUCKET` | output del bootstrap |
| `CF_DISTRIBUTION_ID` | output dello stack `site`, dopo il primo apply |

Non servono secrets: sono tutti valori non sensibili.

### 4. Primo rilascio

1. Lancia il workflow **infra** a mano (*Actions → infra → Run workflow*): crea bucket, certificato, CloudFront e DNS.
   La validazione del certificato e la distribuzione CloudFront richiedono qualche minuto.
2. Copia `CF_DISTRIBUTION_ID` dal riepilogo del job nelle variabili del repository.
3. Lancia il workflow **deploy** a mano. Da qui in poi parte da solo a ogni push su `main`.

## Lavoro quotidiano

- Modifiche al sito (`index.html`, immagini, loghi): push su `main` → deploy automatico.
- Modifiche all'infrastruttura: apri una pull request → il plan compare nel riepilogo del job → merge → apply.
- Per un plan in locale serve l'accesso al bucket dello stato:

  ```bash
  cd infra/site
  terraform init -backend-config="bucket=<TF_STATE_BUCKET>" -backend-config="region=eu-central-1"
  terraform plan
  ```

## Cosa viene pubblicato

Solo i file elencati nel passo *Collect public files* di `deploy.yml`:
`index.html`, `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `og-image.png`, `avatar.webp`, `logos/`.
`tools/`, `infra/` e i file ignorati da git (il PDF del CV) non arrivano mai sul bucket.
Se aggiungi un file pubblico, aggiungilo anche lì.

## Note

- **Cache**: `index.html` 5 minuti, gli altri file 1 giorno. A ogni deploy l'invalidazione `/*` svuota CloudFront.
- **CSP**: definita in `site/main.tf`, già aperta a Umami Cloud. Se aggiungi un altro servizio esterno, aggiungi il suo dominio a `script-src` e `connect-src`.
- **HSTS** con `preload`: dopo il primo rilascio il dominio può essere inviato a hstspreload.org.
  Per i `.dev` HTTPS è comunque obbligatorio.
- **www**: `www.matteoroxis.dev` risponde con un 301 verso `https://matteoroxis.dev` (CloudFront Function).
