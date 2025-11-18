# A2A Weather Agent - Cloud Run Deployment

This guide explains how to deploy the A2A Weather Agent to Google Cloud Run.

## Prerequisites

1. **Google Cloud Account**: Active Google Cloud account with billing enabled
2. **Google Cloud CLI**: Install and authenticate gcloud CLI
3. **Docker**: Docker installed locally (optional if using Cloud Build)
4. **Project Setup**: Google Cloud project with required APIs enabled

## Quick Deployment

### Option 1: Automated Script (Recommended)

```bash
# Make the script executable
chmod +x deploy-cloudrun.sh

# Run the deployment script
./deploy-cloudrun.sh
```

### Option 2: Manual Deployment

1. **Set up Google Cloud Project**:
```bash
# Set your project ID
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable cloudbuild.googleapis.com run.googleapis.com containerregistry.googleapis.com
```

2. **Build and Deploy**:
```bash
# Build using Cloud Build
gcloud builds submit --tag gcr.io/$PROJECT_ID/a2a-weather-agent

# Deploy to Cloud Run
gcloud run deploy a2a-weather-agent \
    --image gcr.io/$PROJECT_ID/a2a-weather-agent \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 1 \
    --timeout 900s \
    --concurrency 1000 \
    --max-instances 10
```

## Configuration

### Environment Variables

The following environment variables are automatically configured:

- `PORT=8080`: Cloud Run port
- `GOOGLE_CLOUD_PROJECT_ID`: Your Google Cloud project ID
- `GOOGLE_CLOUD_LOCATION=us-central1`: Default region
- `MODEL_NAME=gemini-1.5-flash`: Default Gemini model

### Resource Allocation

- **Memory**: 2 GB
- **CPU**: 1 vCPU
- **Timeout**: 15 minutes
- **Concurrency**: 1000 concurrent requests
- **Max Instances**: 10

## Security Setup

### 1. API Keys via Secret Manager

Store your API keys securely in Google Secret Manager:

```bash
# Create secret for OpenWeather API key
echo -n "your-openweather-api-key" | gcloud secrets create openweather-api-key --data-file=-

# Create secret for GNews API key  
echo -n "your-gnews-api-key" | gcloud secrets create gnews-api-key --data-file=-

# Grant Cloud Run access to secrets
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$PROJECT_ID-compute@developer.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```

### 2. Service Account (Optional)

Create a dedicated service account for enhanced security:

```bash
# Create service account
gcloud iam service-accounts create a2a-weather-agent

# Grant necessary permissions
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:a2a-weather-agent@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"

# Deploy with custom service account
gcloud run deploy a2a-weather-agent \
    --image gcr.io/$PROJECT_ID/a2a-weather-agent \
    --service-account="a2a-weather-agent@$PROJECT_ID.iam.gserviceaccount.com"
```

## Monitoring and Debugging

### View Logs
```bash
# Tail logs in real-time
gcloud run logs tail --service=a2a-weather-agent

# View specific log entries
gcloud run logs read --service=a2a-weather-agent --limit=50
```

### Health Checks
- **Health Endpoint**: `/_stcore/health`
- **Liveness Probe**: Checks every 30 seconds
- **Readiness Probe**: Checks every 10 seconds

### Performance Monitoring
```bash
# View service details
gcloud run services describe a2a-weather-agent --region=us-central1

# Check resource usage
gcloud run services describe a2a-weather-agent --region=us-central1 --format="table(metadata.name,status.conditions[0].type,status.conditions[0].status)"
```

## Scaling and Performance

### Auto-scaling Configuration
- **Min Instances**: 0 (cost-effective)
- **Max Instances**: 10 (adjust based on expected load)
- **CPU Allocation**: Always allocated (recommended for Streamlit)

### Performance Optimization
1. **Cold Start Optimization**: App uses health checks to maintain warm instances
2. **Memory Allocation**: 2GB for optimal Streamlit performance
3. **Concurrency**: Set to 1000 for high throughput

## Cost Optimization

### Tips for Cost Management
1. **Min Instances**: Keep at 0 unless you need instant response
2. **Memory**: Adjust from 2GB to 1GB if sufficient
3. **CPU**: Reduce to 0.5 vCPU for lighter workloads
4. **Timeout**: Reduce from 900s if requests are typically faster

### Estimated Costs (USD/month)
- **Light Usage** (1000 requests): ~$1-5
- **Medium Usage** (10,000 requests): ~$10-25  
- **Heavy Usage** (100,000 requests): ~$50-150

## Troubleshooting

### Common Issues

1. **Authentication Errors**:
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   ```

2. **API Not Enabled**:
   ```bash
   gcloud services enable run.googleapis.com cloudbuild.googleapis.com
   ```

3. **Memory Issues**: Increase memory allocation in `cloudrun-service.yaml`

4. **Timeout Issues**: Increase timeout in deployment configuration

### Debug Commands
```bash
# Check service status
gcloud run services list

# Describe service configuration  
gcloud run services describe a2a-weather-agent --region=us-central1

# View recent deployments
gcloud run revisions list --service=a2a-weather-agent --region=us-central1
```

## Updates and Maintenance

### Deploying Updates
```bash
# Rebuild and deploy
gcloud builds submit --tag gcr.io/$PROJECT_ID/a2a-weather-agent
gcloud run deploy a2a-weather-agent --image gcr.io/$PROJECT_ID/a2a-weather-agent
```

### Rolling Back
```bash
# List revisions
gcloud run revisions list --service=a2a-weather-agent --region=us-central1

# Rollback to previous revision
gcloud run services update-traffic a2a-weather-agent --to-revisions=REVISION_NAME=100 --region=us-central1
```

## Clean Up

### Delete Resources
```bash
# Delete Cloud Run service
gcloud run services delete a2a-weather-agent --region=us-central1

# Delete container images
gcloud container images delete gcr.io/$PROJECT_ID/a2a-weather-agent

# Delete secrets (if created)
gcloud secrets delete openweather-api-key
gcloud secrets delete gnews-api-key
```

## Support

For issues specific to this deployment:
1. Check the [troubleshooting section](#troubleshooting)
2. Review Cloud Run logs
3. Verify API keys and permissions
4. Check Google Cloud quotas and billing

For Google Cloud Run specific issues, consult the [official documentation](https://cloud.google.com/run/docs).