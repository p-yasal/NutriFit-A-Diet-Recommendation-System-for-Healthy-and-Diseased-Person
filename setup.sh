#!/bin/bash

# NutriFit Local Setup Script
# This script sets up and runs the backend locally for development

set -e

echo "=== NutriFit Backend Setup ==="

# Navigate to backend directory
cd "$(dirname "$0")/backend"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create data directory
mkdir -p data

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Load disease data
echo "Loading disease data..."
python manage.py load_diseases

# Check if superuser exists
echo ""
echo "=== Setup Complete ==="
echo ""
echo "To create a superuser for admin access, run:"
echo "  cd backend && source venv/bin/activate && python manage.py createsuperuser"
echo ""
echo "To start the development server, run:"
echo "  cd backend && source venv/bin/activate && python manage.py runserver"
echo ""
echo "API will be available at: http://localhost:8000/api/"
echo "Admin panel will be available at: http://localhost:8000/admin/"
