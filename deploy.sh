#!/bin/bash
set -e

# Configuration
SERVER_IP="188.121.118.24"
SSH_KEY="/Users/amirhossein/.ssh/f1"
REMOTE_USER="ubuntu"
PROJECT_DIR="/home/ubuntu/fastapi-portfolio"
DOMAIN="amirhossein420.ir"

echo "=== Starting Deployment to $SERVER_IP as $REMOTE_USER ==="

# 1. Stop old services
echo "Stopping old services..."
# We use sudo for system commands
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $REMOTE_USER@$SERVER_IP "sudo systemctl stop nginx || true; sudo systemctl stop apache2 || true; sudo pkill -f 'python' || true"

# 2. Create directory
echo "Creating remote directory..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $REMOTE_USER@$SERVER_IP "mkdir -p $PROJECT_DIR"

# 3. Compress and Upload files
echo "Uploading files..."
# Rsync to user directory doesn't need sudo usually, if we own it.
rsync -avz -e "ssh -i $SSH_KEY -o StrictHostKeyChecking=no" --exclude 'venv' --exclude '__pycache__' --exclude '.git' --exclude 'deploy.sh' ./ $REMOTE_USER@$SERVER_IP:$PROJECT_DIR/

# 4. Setup Remote Environment
echo "Setting up remote environment..."
ssh -i $SSH_KEY -o StrictHostKeyChecking=no $REMOTE_USER@$SERVER_IP << 'EOF'
    set -e
    cd /home/ubuntu/fastapi-portfolio
    
    # Install dependencies (requires sudo)
    sudo apt-get update
    sudo apt-get install -y python3-venv python3-pip nginx certbot python3-certbot-nginx

    # Create venv if not exists
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi

    # Install Python requirements
    ./venv/bin/pip install --upgrade pip
    ./venv/bin/pip install -r requirements.txt
    
    # Setup Systemd
    sudo cp fastapi_portfolio.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable fastapi_portfolio
    sudo systemctl restart fastapi_portfolio

    # Setup Nginx
    sudo rm -f /etc/nginx/sites-enabled/default
    sudo cp nginx.conf /etc/nginx/sites-available/amirhossein420.ir
    sudo ln -sf /etc/nginx/sites-available/amirhossein420.ir /etc/nginx/sites-enabled/
    sudo nginx -t
    sudo systemctl restart nginx
EOF

echo "=== Deployment Complete ==="
