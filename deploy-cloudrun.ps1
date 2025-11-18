# Deploy A2A Weather Agent to Google Cloud Run (PowerShell)
# This script builds and deploys the application using Cloud Build

param(
    [Parameter(Mandatory=$false)]
    [string]$ProjectId = "",
    
    [Parameter(Mandatory=$false)]
    [string]$Region = "us-central1",
    
    [Parameter(Mandatory=$false)]
    [string]$ServiceName = "a2a-weather-agent"
)

# Functions for colored output
function Write-Status {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "⚠️ $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

function Write-Info {
    param([string]$Message)
    Write-Host "📋 $Message" -ForegroundColor Blue
}

Write-Host "🚀 Deploying A2A Weather Agent to Google Cloud Run" -ForegroundColor Blue
Write-Host "====================================================" -ForegroundColor Blue

# Check if gcloud is installed
try {
    $null = Get-Command gcloud -ErrorAction Stop
    Write-Status "Google Cloud CLI found"
} catch {
    Write-Error "gcloud CLI is not installed. Please install it first."
    Write-Host "Visit: https://cloud.google.com/sdk/docs/install"
    exit 1
}

# Get or set project ID
if ([string]::IsNullOrEmpty($ProjectId)) {
    try {
        $ProjectId = gcloud config get-value project 2>$null
        if ([string]::IsNullOrEmpty($ProjectId)) {
            throw "No project set"
        }
    } catch {
        Write-Error "No Google Cloud project found. Please set your project:"
        Write-Host "gcloud config set project YOUR_PROJECT_ID"
        exit 1
    }
}

Write-Info "📋 Project: $ProjectId"
Write-Info "🌍 Region: $Region"
Write-Info "� Service: $ServiceName"
Write-Host ""

# Enable required APIs
Write-Info "⚙️ Enabling required APIs..."
try {
    gcloud services enable cloudbuild.googleapis.com run.googleapis.com containerregistry.googleapis.com secretmanager.googleapis.com aiplatform.googleapis.com --project="$ProjectId"
    Write-Status "Required APIs enabled"
} catch {
    Write-Warning "Some APIs might already be enabled"
}

# Check if secret exists for API key
Write-Info "� Checking for API key secret..."
try {
    gcloud secrets describe "lfs-api" --project="$ProjectId" 2>$null
    Write-Status "API key secret found"
} catch {
    Write-Warning "API key secret 'lfs-api' not found"
    Write-Host "You may need to create this secret with your Google API key:"
    Write-Host "gcloud secrets create lfs-api --data-file=api_key.txt"
}

# Submit build using Cloud Build
Write-Info "🏗️ Starting Cloud Build..."
Write-Host "This will build and deploy the application with both MCP server and Streamlit app." -ForegroundColor Cyan

try {
    gcloud builds submit --config cloudbuild.yaml --substitutions=_REGION=$Region,_SERVICE_NAME=$ServiceName . --project="$ProjectId"
    Write-Status "Build and deployment completed!"
} catch {
    Write-Error "Build failed: $_"
    exit 1
}

# Get service URL
Write-Info "🔍 Getting service URL..."
try {
    $ServiceUrl = gcloud run services describe $ServiceName --region="$Region" --project="$ProjectId" --format="value(status.url)" 2>$null
    
    if (-not [string]::IsNullOrEmpty($ServiceUrl)) {
        Write-Host ""
        Write-Host "🎉 Deployment successful!" -ForegroundColor Green
        Write-Host "====================================================" -ForegroundColor Green
        Write-Host "🌐 Service URL: $ServiceUrl" -ForegroundColor Green
        Write-Host "🤖 Multi-Agent System: Weather, Air Quality, Geocoding, News, Historical Trends" -ForegroundColor Green
        Write-Host "📱 Features: ZIP Code Lookup, Natural Language Queries" -ForegroundColor Green
        Write-Host ""
        Write-Host "📊 Logs: gcloud run services logs read $ServiceName --region=$Region" -ForegroundColor Blue
        Write-Host "📋 Describe: gcloud run services describe $ServiceName --region=$Region" -ForegroundColor Blue
    } else {
        Write-Warning "Could not get service URL. Check deployment status."
    }
} catch {
    Write-Warning "Deployment may have completed but couldn't retrieve service URL"
}

Write-Host ""
Write-Info "🔧 Useful commands:"
Write-Host "View logs:     gcloud run services logs read $ServiceName --region=$Region --follow"
Write-Host "Update service: gcloud builds submit --config cloudbuild.yaml ."
Write-Host "Delete service: gcloud run services delete $ServiceName --region=$Region"

Write-Status "Deployment script completed!"