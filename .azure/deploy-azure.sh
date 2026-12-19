#!/usr/bin/env bash
# ── Govisk ExecCom — Azure App Service Deployment Script ─────────────────────
# Region: UK South (uksouth) — UK data residency
# Run once to provision; subsequent deploys: az webapp deploy (or GitHub Actions)
#
# Prerequisites:
#   az login
#   az account set --subscription "<your-subscription-id>"

set -euo pipefail

# ── Config — edit these ───────────────────────────────────────────────────────
RESOURCE_GROUP="govisk-rg"
LOCATION="uksouth"                          # UK South (London)
APP_SERVICE_PLAN="govisk-plan"
APP_NAME="govisk-execcom-portal"
PYTHON_VERSION="3.11"
SKU="B1"                                    # Basic B1 ~£10/mo; upgrade to P1v3 for prod
STORAGE_ACCOUNT="goviskdata"               # must be globally unique, lowercase, ≤24 chars
FILE_SHARE="govisk-data"
MOUNT_PATH="/data"

# ── 1. Resource group ─────────────────────────────────────────────────────────
echo "[1/8] Creating resource group $RESOURCE_GROUP in $LOCATION..."
az group create --name "$RESOURCE_GROUP" --location "$LOCATION"

# ── 2. App Service Plan ───────────────────────────────────────────────────────
echo "[2/8] Creating App Service Plan ($SKU)..."
az appservice plan create \
    --name "$APP_SERVICE_PLAN" \
    --resource-group "$RESOURCE_GROUP" \
    --sku "$SKU" \
    --is-linux

# ── 3. Web App ────────────────────────────────────────────────────────────────
echo "[3/8] Creating Web App $APP_NAME..."
az webapp create \
    --resource-group "$RESOURCE_GROUP" \
    --plan "$APP_SERVICE_PLAN" \
    --name "$APP_NAME" \
    --runtime "PYTHON|$PYTHON_VERSION" \
    --startup-file "uvicorn api.gateway:app --host 0.0.0.0 --port 8000 --workers 1"

# ── 4. Storage account + file share (replaces Render /data disk) ─────────────
echo "[4/8] Creating Storage Account for persistent data..."
az storage account create \
    --name "$STORAGE_ACCOUNT" \
    --resource-group "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    --sku Standard_LRS \
    --kind StorageV2 \
    --https-only true \
    --min-tls-version TLS1_2

STORAGE_KEY=$(az storage account keys list \
    --resource-group "$RESOURCE_GROUP" \
    --account-name "$STORAGE_ACCOUNT" \
    --query "[0].value" -o tsv)

az storage share create \
    --name "$FILE_SHARE" \
    --account-name "$STORAGE_ACCOUNT" \
    --account-key "$STORAGE_KEY" \
    --quota 1

# ── 5. Mount file share as /data ─────────────────────────────────────────────
echo "[5/8] Mounting Azure Files share at $MOUNT_PATH..."
az webapp config storage-account add \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --custom-id govisk-data-mount \
    --storage-type AzureFiles \
    --account-name "$STORAGE_ACCOUNT" \
    --share-name "$FILE_SHARE" \
    --access-key "$STORAGE_KEY" \
    --mount-path "$MOUNT_PATH"

# ── 6. App settings (env vars) ────────────────────────────────────────────────
echo "[6/8] Configuring environment variables..."
echo "  ⚠  Edit this section to add your API keys before running!"
az webapp config appsettings set \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --settings \
        DATA_DIR="$MOUNT_PATH" \
        ENVIRONMENT="production" \
        SCM_DO_BUILD_DURING_DEPLOYMENT="true" \
        WEBSITE_HTTPLOGGING_RETENTION_DAYS="7"
        # Add your secrets here — do NOT commit them:
        # SESSION_SECRET="<your-secret>"
        # PERPLEXITY_API_KEY="<key>"
        # GROQ_API_KEY="<key>"
        # LLM7_API_KEY="<key>"
        # MISTRAL_API_KEY="<key>"

# ── 7. HTTPS only + TLS 1.2 minimum ─────────────────────────────────────────
echo "[7/8] Enforcing HTTPS and TLS 1.2..."
az webapp update \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --https-only true

az webapp config set \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --min-tls-version "1.2" \
    --ftps-state "Disabled"

# ── 8. Deploy code from local zip ────────────────────────────────────────────
echo "[8/8] Deploying application code..."
az webapp up \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --sku "$SKU" \
    --logs

echo ""
echo "✅  Deployment complete."
echo "    URL: https://${APP_NAME}.azurewebsites.net"
echo "    Portal: https://${APP_NAME}.azurewebsites.net/portal"
echo "    Health: https://${APP_NAME}.azurewebsites.net/health"
echo ""
echo "Next steps:"
echo "  1. Add your API keys: az webapp config appsettings set --name $APP_NAME --resource-group $RESOURCE_GROUP --settings PERPLEXITY_API_KEY=..."
echo "  2. Set a custom domain in Azure Portal (optional)"
echo "  3. Run the corpus ingest once to populate /data"
