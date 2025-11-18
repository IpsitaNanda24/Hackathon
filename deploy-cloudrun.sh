#!/bin/bash

# Deploy A2A Weather Agent to Google Cloud Run
# This script builds and deploys the application using Cloud Build

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SERVICE_NAME="a2a-weather-agent"
REGION="us-central1"

echo -e "${BLUE}🚀 Deploying A2A Weather Agent to Google Cloud Run${NC}"
echo "=================================="

# Check if gcloud is installed and configured
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ gcloud CLI is not installed or not in PATH${NC}"
    echo "Please install gcloud CLI: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Get current project
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}❌ No active GCP project set${NC}"
    echo "Please run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

echo -e "${BLUE}📋 Project: ${PROJECT_ID}${NC}"
echo -e "${BLUE}🌍 Region: ${REGION}${NC}"
echo -e "${BLUE}🔧 Service: ${SERVICE_NAME}${NC}"
echo ""

# Enable required APIs
echo -e "${YELLOW}⚙️ Enabling required APIs...${NC}"
gcloud services enable \
    cloudbuild.googleapis.com \
    run.googleapis.com \
    containerregistry.googleapis.com \
    secretmanager.googleapis.com \
    aiplatform.googleapis.com

# Check if secret exists for API key
echo -e "${YELLOW}� Checking for API key secret...${NC}"
if ! gcloud secrets describe "lfs-api" &>/dev/null; then
    echo -e "${YELLOW}⚠️ API key secret 'lfs-api' not found${NC}"
    echo "You may need to create this secret with your Google API key:"
    echo "gcloud secrets create lfs-api --data-file=api_key.txt"
else
    echo -e "${GREEN}✅ API key secret found${NC}"
fi

# Submit build
echo -e "${YELLOW}🏗️ Starting Cloud Build...${NC}"
echo "This will build and deploy the application with both MCP server and Streamlit app."

gcloud builds submit \
    --config cloudbuild.yaml \
    --substitutions=_REGION=$REGION,_SERVICE_NAME=$SERVICE_NAME \
    .

# Get the service URL
echo -e "${YELLOW}🔍 Getting service URL...${NC}"
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)" 2>/dev/null || echo "")

if [ ! -z "$SERVICE_URL" ]; then
    echo ""
    echo -e "${GREEN}🎉 Deployment successful!${NC}"
    echo "=================================="
    echo -e "${GREEN}🌐 Service URL: ${SERVICE_URL}${NC}"
    echo -e "${GREEN}🤖 Multi-Agent System: Weather, Air Quality, Geocoding, News, Historical Trends${NC}"
    echo -e "${GREEN}📱 Features: ZIP Code Lookup, Natural Language Queries${NC}"
    echo ""
    echo -e "${BLUE}� Logs: gcloud run services logs read ${SERVICE_NAME} --region=${REGION}${NC}"
    echo -e "${BLUE}📋 Describe: gcloud run services describe ${SERVICE_NAME} --region=${REGION}${NC}"
else
    echo -e "${RED}❌ Could not get service URL. Check deployment status.${NC}"
fi

echo ""
echo -e "${BLUE}🔧 Useful commands:${NC}"
echo "View logs:     gcloud run services logs read $SERVICE_NAME --region=$REGION --follow"
echo "Update service: gcloud builds submit --config cloudbuild.yaml ."
echo "Delete service: gcloud run services delete $SERVICE_NAME --region=$REGION"