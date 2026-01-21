#!/bin/bash
# Quick start script for Yoga Coach

echo "🧘 Starting Yoga Coach..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create a .env file with your GEMINI_API_KEY"
    echo "See .env.example for reference"
    echo ""
fi

# Run the application
python -m app.main
