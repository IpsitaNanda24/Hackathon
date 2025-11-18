#!/usr/bin/env pwsh
# Deploy A2A Weather Intelligence System to Google Cloud Run
# Optimized for performance with proper error handling

param(
    [string]$ProjectId = "",
    [string]$Region = "us-central1",
    [string]$ServiceName = "a2a-weather-agent"
)

Write-Host "🚀 A2A Weather Intelligence - Cloud Run Deployment" -ForegroundColor Cyan
Write-Host "=" * 60

# Check if gcloud is installed
if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Error: gcloud CLI is not installed" -ForegroundColor Red
    Write-Host "Please install: https://cloud.google.com/sdk/docs/install" -ForegroundColor Yellow
    exit 1
}

# Get project ID if not provided
if ([string]::IsNullOrEmpty($ProjectId)) {
    $ProjectId = gcloud config get-value project 2>$null
    if ([string]::IsNullOrEmpty($ProjectId)) {
        Write-Host "❌ Error: No GCP project configured" -ForegroundColor Red
        Write-Host "Run: gcloud config set project YOUR_PROJECT_ID" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host "📋 Configuration:" -ForegroundColor Cyan
Write-Host "   Project ID: $ProjectId"
Write-Host "   Region: $Region"
Write-Host "   Service Name: $ServiceName"
Write-Host ""

# Confirm deployment
$confirmation = Read-Host "Deploy to Cloud Run? (y/n)"
if ($confirmation -ne 'y') {
    Write-Host "Deployment cancelled" -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "🔧 Step 1: Enabling required APIs..." -ForegroundColor Cyan
gcloud services enable run.googleapis.com cloudbuild.googleapis.com containerregistry.googleapis.com --project=$ProjectId
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to enable APIs" -ForegroundColor Red
    exit 1
}
Write-Host "✅ APIs enabled" -ForegroundColor Green
Write-Host ""

Write-Host "🏗️ Step 2: Building and deploying with Cloud Build..." -ForegroundColor Cyan
gcloud builds submit --config=cloudbuild.yaml --project=$ProjectId
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Build and deployment failed" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Build and deployment successful" -ForegroundColor Green
Write-Host ""

Write-Host "🔍 Step 3: Getting service URL..." -ForegroundColor Cyan
$serviceUrl = gcloud run services describe $ServiceName --region=$Region --project=$ProjectId --format="value(status.url)" 2>$null
if ([string]::IsNullOrEmpty($serviceUrl)) {
    Write-Host "⚠️ Warning: Could not retrieve service URL" -ForegroundColor Yellow
    $serviceUrl = "Check Cloud Console"
}
Write-Host "✅ Service URL: $serviceUrl" -ForegroundColor Green
Write-Host ""

Write-Host "🎉 Deployment Complete!" -ForegroundColor Green
Write-Host "=" * 60
Write-Host ""
Write-Host "📊 Access your application:" -ForegroundColor Cyan
Write-Host "   🌐 Web UI: $serviceUrl" -ForegroundColor White
Write-Host "   🏥 Health Check: $serviceUrl/_stcore/health" -ForegroundColor White
Write-Host "   📖 MCP Docs: $serviceUrl:8001/docs" -ForegroundColor White
Write-Host ""
Write-Host "📋 Useful commands:" -ForegroundColor Cyan
Write-Host "   View logs: gcloud run services logs tail $ServiceName --region=$Region --project=$ProjectId" -ForegroundColor White
Write-Host "   View service: gcloud run services describe $ServiceName --region=$Region --project=$ProjectId" -ForegroundColor White
Write-Host "   Delete service: gcloud run services delete $ServiceName --region=$Region --project=$ProjectId" -ForegroundColor White
Write-Host ""
Write-Host "✅ A2A Weather Intelligence System is live!" -ForegroundColor Green
