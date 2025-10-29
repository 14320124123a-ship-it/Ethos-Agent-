#!/bin/bash

# Deployment script for Ethos Agent

echo "Starting deployment of Ethos Agent..."

# Check if fly CLI is installed
if ! command -v fly &> /dev/null
then
    echo "Fly CLI could not be found. Please install it first."
    exit 1
fi

# Set the app name
APP_NAME="ethos-agent"

echo "Deploying to Fly.io..."
fly deploy --app $APP_NAME

if [ $? -eq 0 ]; then
    echo "Deployment successful!"
    echo "Checking deployment status..."
    fly status --app $APP_NAME
else
    echo "Deployment failed!"
    exit 1
fi