# A2A Weather Agent - Google Cloud Setup Script
# Run this script BEFORE deploying to set up your Google Cloud environment

param(
    [Parameter(Mandatory=$true)]
    [string]$ProjectId,
    
    [Parameter(Mandatory=$false)]
    [string]$Region = "us-central1",
    
    [Parameter(Mandatory=$false)]
    [string]$OpenWeatherApiKey = "",
    
    [Parameter(Mandatory=$false)]
    [string]$GNewsApiKey = ""
)

Write-Host "🔧 Setting up Google Cloud Environment for A2A Weather Agent" -ForegroundColor Blue
Write-Host "=============================================================" -ForegroundColor Blue

# Function to print colored output
function Write-Status {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "⚠️  $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

# Check if gcloud is installed
try {
    $null = Get-Command gcloud -ErrorAction Stop
    Write-Status "Google Cloud CLI found"
} catch {
    Write-Error "gcloud CLI is not installed. Please install it first."
    Write-Host "Visit: https://cloud.google.com/sdk/docs/install"
    exit 1
}

# Set up project
Write-Host "📋 Setting up project: $ProjectId" -ForegroundColor Blue
try {
    gcloud config set project $ProjectId
    Write-Status "Project set to $ProjectId"
} catch {
    Write-Error "Failed to set project: $_"
    exit 1
}

# Enable required APIs
Write-Host "🔧 Enabling required Google Cloud APIs..." -ForegroundColor Blue
$apis = @(
    "cloudbuild.googleapis.com",
    "run.googleapis.com", 
    "containerregistry.googleapis.com",
    "secretmanager.googleapis.com",
    "aiplatform.googleapis.com"
)

foreach ($api in $apis) {
    try {
        gcloud services enable $api --project=$ProjectId
        Write-Status "Enabled $api"
    } catch {
        Write-Error "Failed to enable ${api}: $($_.Exception.Message)"
    }
}

# Set up Secret Manager for API keys
Write-Host "🔐 Setting up Secret Manager..." -ForegroundColor Blue

if (-not [string]::IsNullOrEmpty($OpenWeatherApiKey)) {
    try {
        Write-Output $OpenWeatherApiKey | gcloud secrets create openweather-api-key --data-file=- --project=$ProjectId
        Write-Status "Created openweather-api-key secret"
    } catch {
        Write-Warning "OpenWeather API key secret might already exist or failed to create"
    }
} else {
    Write-Warning "No OpenWeather API key provided. You can add it later with:"
    Write-Host "echo 'your-key' | gcloud secrets create openweather-api-key --data-file=-"
}

if (-not [string]::IsNullOrEmpty($GNewsApiKey)) {
    try {
        Write-Output $GNewsApiKey | gcloud secrets create gnews-api-key --data-file=- --project=$ProjectId
        Write-Status "Created gnews-api-key secret"
    } catch {
        Write-Warning "GNews API key secret might already exist or failed to create"
    }
} else {
    Write-Warning "No GNews API key provided. You can add it later with:"
    Write-Host "echo 'your-key' | gcloud secrets create gnews-api-key --data-file=-"
}

# Set up IAM permissions
Write-Host "👤 Setting up IAM permissions..." -ForegroundColor Blue
try {
    $computeServiceAccount = "$ProjectId-compute@developer.gserviceaccount.com"
    
    # Grant secret manager access to default compute service account
    gcloud projects add-iam-policy-binding $ProjectId --member="serviceAccount:$computeServiceAccount" --role="roles/secretmanager.secretAccessor"
    Write-Status "Granted Secret Manager access to compute service account"
    
    # Grant AI Platform access
    gcloud projects add-iam-policy-binding $ProjectId --member="serviceAccount:$computeServiceAccount" --role="roles/aiplatform.user"
    Write-Status "Granted AI Platform access to compute service account"
    
} catch {
    Write-Warning "Some IAM permissions might not have been set correctly"
}

# Create .env file for local development
Write-Host "📝 Creating .env file for local development..." -ForegroundColor Blue
$envContent = @"
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT_ID=$ProjectId
GOOGLE_CLOUD_LOCATION=$Region

# Server Configuration  
PORT=8080

# Agent Configuration
MODEL_NAME=gemini-1.5-flash

# API Keys (for local development - use Secret Manager in production)
# OPENWEATHER_API_KEY=your-openweather-api-key-here
# GNEWS_API_KEY=your-gnews-api-key-here
"@

$envContent | Set-Content ".env"
Write-Status "Created .env file"

Write-Host ""
Write-Host "🎉 Google Cloud Environment Setup Complete!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host "Project ID: $ProjectId" -ForegroundColor Blue
Write-Host "Region: $Region" -ForegroundColor Blue
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Add your API keys to the .env file for local development"
Write-Host "2. Run: .\deploy-cloudrun.ps1 to deploy to Cloud Run"
Write-Host "3. Test your application locally with: streamlit run app.py"
Write-Host ""
Write-Host "Useful Commands:" -ForegroundColor Blue
Write-Host "- View secrets: gcloud secrets list"
Write-Host "- Add secret: echo 'value' | gcloud secrets create secret-name --data-file=-"
Write-Host "- Deploy app: .\deploy-cloudrun.ps1"