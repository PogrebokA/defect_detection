#!/bin/sh
set -eu
printf %s "$DB_PASSWORD" | vault kv put secret/defects/db host=db port=5432 dbname=defect_detection user=app_user password=-
vault policy write defects-read - <<'EOF'
path "secret/data/defects/db" {
  capabilities = ["read"]
}
EOF
vault token create -no-default-policy -policy=defects-read -ttl=24h -field=token > /tokens/reader
chmod 400 /tokens/reader
chown 10001 /tokens/reader
