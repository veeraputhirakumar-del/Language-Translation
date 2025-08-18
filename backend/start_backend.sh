#!/bin/bash

echo "🚀 Starting Tamil ↔ English Translator Backend..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created successfully!"
    echo
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo
    echo "⚠️  Warning: .env file not found!"
    echo "Please copy env.example to .env and configure your Google Cloud credentials"
    echo
    cp env.example .env
    echo "✅ .env file created from template. Please edit it with your credentials."
    echo
fi

# Start the backend
echo "🌐 Starting Flask server..."
python run.py
