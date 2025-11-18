# Deploy A2A Weather Intelligence System to Google Cloud Run
# This script builds and deploys the application to Cloud Run

Write-Host "🚀 Deploying A2A Weather Intelligence System to Cloud Run" -ForegroundColor Cyan
Write-Host "=" * 60

# Configuration
$PROJECT_ID = "173701449015"
$REGION = "us-central1"
$SERVICE_NAME = "a2a-weather-intelligence"
$IMAGE_NAME = "gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Step 1: Set the project
Write-Host "`n📋 Step 1: Setting GCP project..." -ForegroundColor Yellow
gcloud config set project $PROJECT_ID

# Step 2: Enable required APIs
Write-Host "`n🔧 Step 2: Enabling required APIs..." -ForegroundColor Yellow
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

# Step 3: Build the container image
Write-Host "`n🔨 Step 3: Building container image..." -ForegroundColor Yellow
gcloud builds submit --tag $IMAGE_NAME

# Step 4: Deploy to Cloud Run
Write-Host "`n🚀 Step 4: Deploying to Cloud Run..." -ForegroundColor Yellow
gcloud run deploy $SERVICE_NAME `
    --image $IMAGE_NAME `
    --platform managed `
    --region $REGION `
    --allow-unauthenticated `
    --port 8501 `
    --memory 2Gi `
    --cpu 2 `
    --timeout 300 `
    --set-env-vars "OPENWEATHER_API_KEY=$env:OPENWEATHER_API_KEY,GOOGLE_API_KEY=$env:GOOGLE_API_KEY,GNEWS_API_KEY=$env:GNEWS_API_KEY,MCP_SERVER_URL=http://localhost:8001,GOOGLE_CLOUD_PROJECT=$PROJECT_ID"

# Step 5: Get the service URL
Write-Host "`n✅ Deployment complete!" -ForegroundColor Green
Write-Host "`n📍 Getting service URL..." -ForegroundColor Yellow
$SERVICE_URL = gcloud run services describe $SERVICE_NAME --platform managed --region $REGION --format 'value(status.url)'

Write-Host "`n🎉 Deployment successful!" -ForegroundColor Green
Write-Host "=" * 60
Write-Host "Service URL: $SERVICE_URL" -ForegroundColor Cyan
Write-Host "=" * 60
Write-Host "`n📝 Next steps:"
Write-Host "1. Visit the URL above to access your application"
Write-Host "2. Monitor logs: gcloud run logs tail $SERVICE_NAME --region $REGION"
Write-Host "3. Update deployment: Run this script again"
