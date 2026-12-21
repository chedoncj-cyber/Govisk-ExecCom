#!/usr/bin/env bash
# ── Govisk ExecCom — Azure Container Deployment Script ───────────────────────
# Provisions: Resource Group → ACR → App Service Plan → Web App (container)
#             → Azure Files mount → Managed identity AcrPull → HTTPS/TLS
# Region: UK South (uksouth) — UK data residency
#
# Run ONCE to provision. Subsequent deploys happen automatically via
# GitHub Actions (.github/workflows/azure-deploy.yml).
#
# Prerequisites:
#   az login
#   az account set --subscription "<your-subscription-id>"
#   az extension add --name webapp   # if not already installed
#
# After provisioning:
#   1. Copy ACR admin credentials into GitHub repo secrets:
#        AZURE_CREDENTIALS  — from step 9 below (service principal JSON)
#        ACR_LOGIN_SERVER   — printed at end of this script
#        ACR_USERNAME       — printed at end of this script
#        ACR_PASSWORD       — printed at end of this script
#   2. Push to main → GitHub Actions builds image → deploys automatically
#   3. Run RUN_ENFORCEMENT_SCRAPERS.bat to seed /data with live corpus data

set -euo pipefail

# ── Config ────────────────────────────────────────────────────────────────────
RESOURCE_GROUP="govisk-rg"
LOCATION="uksouth"                          # UK South (London)
ACR_NAME="goviskacr"                        # globally unique, lowercase, ≤24 chars
ACR_REPO="govisk-portal"
APP_SERVICE_PLAN="govisk-plan"
APP_NAME="govisk-execcom-portal"
SKU="B1"                                    # Basic B1 ~£10/mo; upgrade to P1v3 for prod
STORAGE_ACCOUNT="goviskdata"               # globally unique, lowercase, ≤24 chars
FILE_SHARE="govisk-data"
MOUNT_PATH="/data"

# ── 1. Resource group ─────────────────────────────────────────────────────────
echo "[1/9] Creating resource group $RESOURCE_GROUP in $LOCATION..."
az group create \
    --name "$RESOURCE_GROUP" \
    --location "$LOCATION"

# ── 2. Azure Container Registry ───────────────────────────────────────────────
echo "[2/9] Creating Azure Container Registry $ACR_NAME..."
az acr create \
    --name "$ACR_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --sku Basic \
    --location "$LOCATION" \
    --admin-enabled true        # admin creds needed for GitHub Actions push

ACR_SERVER=$(az acr show --name "$ACR_NAME" --query loginServer -o tsv)
echo "    ACR login server: $ACR_SERVER"

# ── 3. App Service Plan (Linux) ───────────────────────────────────────────────
echo "[3/9] Creating App Service Plan ($SKU, Linux)..."
az appservice plan create \
    --name "$APP_SERVICE_PLAN" \
    --resource-group "$RESOURCE_GROUP" \
    --sku "$SKU" \
    --is-linux

# ── 4. Web App (container deploy, placeholder image) ─────────────────────────
echo "[4/9] Creating Web App $APP_NAME (container mode)..."
# Uses a public placeholder; GitHub Actions replaces it on first push to main.
az webapp create \
    --resource-group "$RESOURCE_GROUP" \
    --plan "$APP_SERVICE_PLAN" \
    --name "$APP_NAME" \
    --deployment-container-image-name "mcr.microsoft.com/appsvc/staticsite:latest"

# ── 5. Managed identity → AcrPull role ───────────────────────────────────────
echo "[5/9] Enabling managed identity and granting AcrPull..."
az webapp identity assign \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME"

PRINCIPAL_ID=$(az webapp identity show \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --query principalId -o tsv)

ACR_ID=$(az acr show \
    --name "$ACR_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query id -o tsv)

az role assignment create \
    --assignee "$PRINCIPAL_ID" \
    --scope "$ACR_ID" \
    --role AcrPull

# Tell App Service to use managed identity for ACR pulls (no stored password)
az webapp config appsettings set \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --settings \
        DOCKER_REGISTRY_SERVER_URL="https://${ACR_SERVER}" \
        DOCKER_ENABLE_CI="true" \
        acrUseManagedIdentityCreds="true"

# ── 6. Storage account + Azure Files share (persistent /data volume) ──────────
echo "[6/9] Creating Storage Account for persistent data..."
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
    --quota 5                   # 5 GiB — corpus DB + generated reports

# Mount Azure Files as /data inside the container
az webapp config storage-account add \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --custom-id govisk-data-mount \
    --storage-type AzureFiles \
    --account-name "$STORAGE_ACCOUNT" \
    --share-name "$FILE_SHARE" \
    --access-key "$STORAGE_KEY" \
    --mount-path "$MOUNT_PATH"

# ── 7. App settings (non-secret env vars) ─────────────────────────────────────
echo "[7/9] Configuring environment variables..."
echo "  ⚠  Add your API keys after provisioning with:"
echo "     az webapp config appsettings set --name $APP_NAME --resource-group $RESOURCE_GROUP --settings PERPLEXITY_API_KEY=..."
az webapp config appsettings set \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --settings \
        DATA_DIR="$MOUNT_PATH" \
        PORT="8080" \
        ENVIRONMENT="production" \
        PYTHONDONTWRITEBYTECODE="1" \
        PYTHONUNBUFFERED="1" \
        WEBSITES_PORT="8080" \
        WEBSITE_HTTPLOGGING_RETENTION_DAYS="7"
        # Secrets — add these manually or via azd env set:
        # SESSION_SECRET="<bcrypt-hash>"
        # PERPLEXITY_API_KEY="<pplx-...>"
        # ANTHROPIC_API_KEY="<sk-ant-...>"
        # GROQ_API_KEY="<gsk_...>"
        # LLM7_API_KEY="<...>"
        # PORTAL_USERS='{"admin":{"password":"<bcrypt>","role":"admin"}}'

# ── 8. HTTPS only + TLS 1.2 minimum ─────────────────────────────────────────
echo "[8/9] Enforcing HTTPS and TLS 1.2..."
az webapp update \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --https-only true

az webapp config set \
    --resource-group "$RESOURCE_GROUP" \
    --name "$APP_NAME" \
    --min-tls-version "1.2" \
    --ftps-state "Disabled"

# ── 9. GitHub Actions service principal ───────────────────────────────────────
echo "[9/9] Creating service principal for GitHub Actions CI/CD..."
SUBSCRIPTION_ID=$(az account show --query id -o tsv)
SP_JSON=$(az ad sp create-for-rbac \
    --name "govisk-deploy" \
    --role contributor \
    --scopes "/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}" \
    --sdk-auth)

# ACR admin credentials (for GitHub Actions push)
ACR_USERNAME=$(az acr credential show --name "$ACR_NAME" --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name "$ACR_NAME" --query "passwords[0].value" -o tsv)

echo ""
echo "✅  Provisioning complete."
echo "    URL:    https://${APP_NAME}.azurewebsites.net"
echo "    Portal: https://${APP_NAME}.azurewebsites.net/portal"
echo "    Health: https://${APP_NAME}.azurewebsites.net/health"
echo ""
echo "════════════════════════════════════════════════════════════"
echo " ADD THESE TO GitHub → Settings → Secrets → Actions:"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "AZURE_CREDENTIALS:"
echo "$SP_JSON"
echo ""
echo "ACR_LOGIN_SERVER:  $ACR_SERVER"
echo "ACR_USERNAME:      $ACR_USERNAME"
echo "ACR_PASSWORD:      $ACR_PASSWORD"
echo ""
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Next steps:"
echo "  1. Copy the 4 secrets above into GitHub repo secrets"
echo "  2. Push to main → GitHub Actions builds + deploys the container"
echo "  3. Add API keys: az webapp config appsettings set --name $APP_NAME \\"
echo "       --resource-group $RESOURCE_GROUP --settings PERPLEXITY_API_KEY=..."
echo "  4. Run RUN_ENFORCEMENT_SCRAPERS.bat to seed the corpus (/data)"
