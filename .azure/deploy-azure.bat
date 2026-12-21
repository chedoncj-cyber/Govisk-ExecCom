@echo off
title GOVISK — Azure Provisioning
color 0B
echo.
echo  =====================================================
echo   GOVISK ExecCom — Azure Container Deployment
echo   Provisions: ACR + App Service + Storage + Identity
echo   Region: UK South (uksouth)
echo  =====================================================
echo.

REM ── Config ────────────────────────────────────────────────────────────────
set RESOURCE_GROUP=govisk-rg
set LOCATION=uksouth
set ACR_NAME=goviskacr
set ACR_REPO=govisk-portal
set APP_SERVICE_PLAN=govisk-plan
set APP_NAME=govisk-execcom-portal
set SKU=B1
set STORAGE_ACCOUNT=goviskdata
set FILE_SHARE=govisk-data
set MOUNT_PATH=/data

REM ── Check Azure CLI installed ─────────────────────────────────────────────
az --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    color 0C
    echo  ERROR: Azure CLI not found.
    echo  Install from: https://aka.ms/installazurecliwindows
    pause
    exit /b 1
)

REM ── Check logged in ───────────────────────────────────────────────────────
echo  Checking Azure login...
az account show >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo  Not logged in. Opening browser for az login...
    az login
    if %ERRORLEVEL% NEQ 0 (
        color 0C
        echo  Login failed. Exiting.
        pause
        exit /b 1
    )
)

echo.
echo  Logged in. Current subscription:
az account show --query "{Name:name, ID:id, State:state}" --output table
echo.

echo  Press any key to begin provisioning, or Ctrl+C to cancel.
pause >nul
echo.

REM ── STEP 1: Resource Group ────────────────────────────────────────────────
echo  [1/9] Creating resource group %RESOURCE_GROUP% in %LOCATION%...
az group create --name %RESOURCE_GROUP% --location %LOCATION% --output none
if %ERRORLEVEL% NEQ 0 goto :error
echo   Done.

REM ── STEP 2: Azure Container Registry ─────────────────────────────────────
echo  [2/9] Creating Azure Container Registry %ACR_NAME%...
az acr create --name %ACR_NAME% --resource-group %RESOURCE_GROUP% --sku Basic --location %LOCATION% --admin-enabled true --output none
if %ERRORLEVEL% NEQ 0 goto :error

for /f "tokens=*" %%i in ('az acr show --name %ACR_NAME% --query loginServer -o tsv') do set ACR_SERVER=%%i
echo   ACR login server: %ACR_SERVER%

REM ── STEP 3: App Service Plan ──────────────────────────────────────────────
echo  [3/9] Creating App Service Plan %APP_SERVICE_PLAN% (%SKU%, Linux)...
az appservice plan create --name %APP_SERVICE_PLAN% --resource-group %RESOURCE_GROUP% --sku %SKU% --is-linux --output none
if %ERRORLEVEL% NEQ 0 goto :error
echo   Done.

REM ── STEP 4: Web App (container mode) ─────────────────────────────────────
echo  [4/9] Creating Web App %APP_NAME% (container mode)...
az webapp create --resource-group %RESOURCE_GROUP% --plan %APP_SERVICE_PLAN% --name %APP_NAME% --deployment-container-image-name "mcr.microsoft.com/appsvc/staticsite:latest" --output none
if %ERRORLEVEL% NEQ 0 goto :error
echo   Done.

REM ── STEP 5: Managed identity + AcrPull role ───────────────────────────────
echo  [5/9] Enabling managed identity and granting AcrPull...
az webapp identity assign --resource-group %RESOURCE_GROUP% --name %APP_NAME% --output none
if %ERRORLEVEL% NEQ 0 goto :error

for /f "tokens=*" %%i in ('az webapp identity show --resource-group %RESOURCE_GROUP% --name %APP_NAME% --query principalId -o tsv') do set PRINCIPAL_ID=%%i
for /f "tokens=*" %%i in ('az acr show --name %ACR_NAME% --resource-group %RESOURCE_GROUP% --query id -o tsv') do set ACR_ID=%%i

az role assignment create --assignee %PRINCIPAL_ID% --scope %ACR_ID% --role AcrPull --output none
if %ERRORLEVEL% NEQ 0 goto :error

az webapp config appsettings set --resource-group %RESOURCE_GROUP% --name %APP_NAME% --settings DOCKER_REGISTRY_SERVER_URL=https://%ACR_SERVER% DOCKER_ENABLE_CI=true acrUseManagedIdentityCreds=true --output none
echo   Done.

REM ── STEP 6: Storage account + Azure Files ─────────────────────────────────
echo  [6/9] Creating Storage Account %STORAGE_ACCOUNT%...
az storage account create --name %STORAGE_ACCOUNT% --resource-group %RESOURCE_GROUP% --location %LOCATION% --sku Standard_LRS --kind StorageV2 --https-only true --min-tls-version TLS1_2 --output none
if %ERRORLEVEL% NEQ 0 goto :error

for /f "tokens=*" %%i in ('az storage account keys list --resource-group %RESOURCE_GROUP% --account-name %STORAGE_ACCOUNT% --query "[0].value" -o tsv') do set STORAGE_KEY=%%i

az storage share create --name %FILE_SHARE% --account-name %STORAGE_ACCOUNT% --account-key %STORAGE_KEY% --quota 5 --output none
if %ERRORLEVEL% NEQ 0 goto :error

az webapp config storage-account add --resource-group %RESOURCE_GROUP% --name %APP_NAME% --custom-id govisk-data-mount --storage-type AzureFiles --account-name %STORAGE_ACCOUNT% --share-name %FILE_SHARE% --access-key %STORAGE_KEY% --mount-path %MOUNT_PATH% --output none
if %ERRORLEVEL% NEQ 0 goto :error
echo   Done.

REM ── STEP 7: App settings ─────────────────────────────────────────────────
echo  [7/9] Configuring environment variables...
az webapp config appsettings set --resource-group %RESOURCE_GROUP% --name %APP_NAME% --settings DATA_DIR=%MOUNT_PATH% PORT=8080 ENVIRONMENT=production PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 WEBSITES_PORT=8080 WEBSITE_HTTPLOGGING_RETENTION_DAYS=7 --output none
if %ERRORLEVEL% NEQ 0 goto :error
echo   Done.

REM ── STEP 8: HTTPS + TLS 1.2 ──────────────────────────────────────────────
echo  [8/9] Enforcing HTTPS and TLS 1.2...
az webapp update --resource-group %RESOURCE_GROUP% --name %APP_NAME% --https-only true --output none
az webapp config set --resource-group %RESOURCE_GROUP% --name %APP_NAME% --min-tls-version 1.2 --ftps-state Disabled --output none
if %ERRORLEVEL% NEQ 0 goto :error
echo   Done.

REM ── STEP 9: Service principal for GitHub Actions ──────────────────────────
echo  [9/9] Creating service principal for GitHub Actions CI/CD...
for /f "tokens=*" %%i in ('az account show --query id -o tsv') do set SUBSCRIPTION_ID=%%i

az ad sp create-for-rbac --name govisk-deploy --role contributor --scopes /subscriptions/%SUBSCRIPTION_ID%/resourceGroups/%RESOURCE_GROUP% --sdk-auth > "%TEMP%\govisk-sp.json"
if %ERRORLEVEL% NEQ 0 goto :error

for /f "tokens=*" %%i in ('az acr credential show --name %ACR_NAME% --query username -o tsv') do set ACR_USERNAME=%%i
for /f "tokens=*" %%i in ('az acr credential show --name %ACR_NAME% --query "passwords[0].value" -o tsv') do set ACR_PASSWORD=%%i

REM ── SUCCESS ───────────────────────────────────────────────────────────────
color 0A
echo.
echo  =====================================================
echo   DONE! Azure provisioning complete.
echo.
echo   URL:    https://%APP_NAME%.azurewebsites.net
echo   Portal: https://%APP_NAME%.azurewebsites.net/portal
echo   Health: https://%APP_NAME%.azurewebsites.net/health
echo  =====================================================
echo.
echo  =====================================================
echo   ADD THESE 4 SECRETS TO GITHUB:
echo   Repo - Settings - Secrets and variables - Actions
echo  =====================================================
echo.
echo   ACR_LOGIN_SERVER:  %ACR_SERVER%
echo   ACR_USERNAME:      %ACR_USERNAME%
echo   ACR_PASSWORD:      %ACR_PASSWORD%
echo.
echo   AZURE_CREDENTIALS: (saved to %TEMP%\govisk-sp.json)
echo   Open that file, copy the full JSON as AZURE_CREDENTIALS
echo.
echo  =====================================================
echo.
echo  Next steps:
echo   1. Add the 4 secrets above to GitHub repo secrets
echo   2. Push to main - GitHub Actions will build + deploy
echo   3. Add API keys:
echo      az webapp config appsettings set --name %APP_NAME%
echo         --resource-group %RESOURCE_GROUP%
echo         --settings PERPLEXITY_API_KEY=pplx-...
echo   4. Run RUN_ENFORCEMENT_SCRAPERS.bat to seed the corpus
echo.
pause
exit /b 0

:error
color 0C
echo.
echo  ERROR at step above. Check the message and retry.
echo  Common fixes:
echo    - ACR name taken: change ACR_NAME at top of this file
echo    - Storage name taken: change STORAGE_ACCOUNT at top
echo    - Not logged in: run  az login  in a new CMD window
echo.
pause
exit /b 1
