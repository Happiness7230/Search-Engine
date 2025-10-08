#!/usr/bin/env python3
"""
Production deployment script for PrivSearch
"""

import os
import sys
import subprocess
import shutil
import json
import time
from pathlib import Path
from typing import Dict, List, Optional

class PrivSearchDeployer:
    """
    Production deployment manager for PrivSearch
    """
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.deployment_config = {
            'environment': 'production',
            'port': 5000,
            'workers': 4,
            'timeout': 30,
            'max_requests': 1000,
            'max_requests_jitter': 100,
            'preload_app': True,
            'bind': '0.0.0.0:5000',
            'access_log': 'logs/access.log',
            'error_log': 'logs/error.log',
            'pid_file': 'privsearch.pid'
        }
    
    def check_requirements(self) -> bool:
        """Check if all requirements are met for deployment"""
        print("🔍 Checking deployment requirements...")
        
        # Check Python version
        if sys.version_info < (3, 8):
            print("❌ Python 3.8+ required")
            return False
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
        
        # Check required files
        required_files = [
            'app.py', 'requirements.txt', 'config.py',
            'cache_manager.py', 'async_search_engine.py',
            'privacy_utils.py', 'smart_ranking.py'
        ]
        
        for file in required_files:
            if not (self.project_root / file).exists():
                print(f"❌ Required file missing: {file}")
                return False
            print(f"✅ {file}")
        
        # Check if virtual environment is activated (recommended)
        if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
            print("⚠️  Virtual environment not detected (recommended for production)")
        
        return True
    
    def install_dependencies(self) -> bool:
        """Install production dependencies"""
        print("\n📦 Installing dependencies...")
        
        try:
            # Upgrade pip
            subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], 
                         check=True, capture_output=True)
            print("✅ pip upgraded")
            
            # Install requirements
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                         check=True, capture_output=True)
            print("✅ Dependencies installed")
            
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    def setup_directories(self) -> bool:
        """Setup required directories"""
        print("\n📁 Setting up directories...")
        
        directories = ['logs', 'data', 'ssl', 'backups']
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(exist_ok=True)
            print(f"✅ {directory}/")
        
        return True
    
    def setup_environment(self) -> bool:
        """Setup production environment"""
        print("\n🔧 Setting up production environment...")
        
        # Create production .env file if it doesn't exist
        env_file = self.project_root / '.env'
        if not env_file.exists():
            env_example = self.project_root / 'env.example'
            if env_example.exists():
                shutil.copy(env_example, env_file)
                print("✅ Created .env from template")
                print("⚠️  Please edit .env file with your production settings")
            else:
                # Create basic .env
                with open(env_file, 'w') as f:
                    f.write("""# Production Environment Variables
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=change-this-in-production
HOST=0.0.0.0
PORT=5000

# Search Engine API Keys
BING_API_KEY=your_bing_api_key_here
BRAVE_API_KEY=your_brave_api_key_here

# Cache Configuration
CACHE_TTL=600
CACHE_MAX_SIZE=1000

# Rate Limiting
RATE_LIMIT_WINDOW=60
MAX_REQUESTS_PER_WINDOW=10

# Logging
LOG_LEVEL=INFO
ENABLE_FILE_LOGGING=True

# Security
ENABLE_HTTPS=False
""")
                print("✅ Created basic .env file")
                print("⚠️  Please edit .env file with your production settings")
        
        return True
    
    def create_systemd_service(self) -> bool:
        """Create systemd service file"""
        print("\n🔧 Creating systemd service...")
        
        service_content = f"""[Unit]
Description=PrivSearch Meta Search Engine
After=network.target

[Service]
Type=exec
User=www-data
Group=www-data
WorkingDirectory={self.project_root}
Environment=PATH={self.project_root}/venv/bin
ExecStart={self.project_root}/venv/bin/gunicorn --config gunicorn.conf.py app:app
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
        
        service_file = Path('/etc/systemd/system/privsearch.service')
        try:
            with open(service_file, 'w') as f:
                f.write(service_content)
            print("✅ Systemd service created")
            print("⚠️  Run 'sudo systemctl daemon-reload' to reload systemd")
            return True
        except PermissionError:
            print("⚠️  Cannot create systemd service (need sudo)")
            return False
    
    def create_gunicorn_config(self) -> bool:
        """Create Gunicorn configuration"""
        print("\n🔧 Creating Gunicorn configuration...")
        
        config_content = f"""# Gunicorn configuration for PrivSearch
import multiprocessing
import os

# Server socket
bind = "{self.deployment_config['bind']}"
backlog = 2048

# Worker processes
workers = {self.deployment_config['workers']}
worker_class = "sync"
worker_connections = 1000
timeout = {self.deployment_config['timeout']}
keepalive = 2

# Restart workers after this many requests, to help prevent memory leaks
max_requests = {self.deployment_config['max_requests']}
max_requests_jitter = {self.deployment_config['max_requests_jitter']}

# Preload app for better performance
preload_app = {str(self.deployment_config['preload_app']).lower()}

# Logging
accesslog = "{self.deployment_config['access_log']}"
errorlog = "{self.deployment_config['error_log']}"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "privsearch"

# Server mechanics
daemon = False
pidfile = "{self.deployment_config['pid_file']}"
user = None
group = None
tmp_upload_dir = None

# SSL (uncomment and configure for HTTPS)
# keyfile = "ssl/privsearch.key"
# certfile = "ssl/privsearch.crt"

# Environment variables
raw_env = [
    "FLASK_ENV=production",
    "FLASK_DEBUG=False",
]
"""
        
        config_file = self.project_root / 'gunicorn.conf.py'
        with open(config_file, 'w') as f:
            f.write(config_content)
        print("✅ Gunicorn configuration created")
        
        return True
    
    def create_nginx_config(self) -> bool:
        """Create Nginx configuration"""
        print("\n🔧 Creating Nginx configuration...")
        
        nginx_config = """# Nginx configuration for PrivSearch
upstream privsearch {
    server 127.0.0.1:5000;
}

# Rate limiting zones
limit_req_zone $binary_remote_addr zone=search:10m rate=10r/m;
limit_req_zone $binary_remote_addr zone=api:10m rate=30r/m;

server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Referrer-Policy "no-referrer";
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';";

    # Rate limiting
    limit_req zone=search burst=5 nodelay;
    limit_req zone=api burst=10 nodelay;

    # Main application
    location / {
        proxy_pass http://privsearch;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 10s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }

    # Static files caching
    location ~* \\.(css|js|png|jpg|jpeg|gif|ico|svg)$ {
        proxy_pass http://privsearch;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Health check
    location /test {
        proxy_pass http://privsearch;
        access_log off;
    }

    # Logging
    access_log /var/log/nginx/privsearch_access.log;
    error_log /var/log/nginx/privsearch_error.log;
}

# HTTPS configuration (uncomment and configure SSL certificates)
# server {
#     listen 443 ssl http2;
#     server_name your-domain.com www.your-domain.com;
#
#     ssl_certificate /path/to/your/certificate.crt;
#     ssl_certificate_key /path/to/your/private.key;
#     ssl_protocols TLSv1.2 TLSv1.3;
#     ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
#     ssl_prefer_server_ciphers off;
#
#     # Same configuration as HTTP server
#     # ... (copy from above)
# }
"""
        
        nginx_file = self.project_root / 'nginx.conf'
        with open(nginx_file, 'w') as f:
            f.write(nginx_config)
        print("✅ Nginx configuration created")
        print("⚠️  Copy to /etc/nginx/sites-available/privsearch and enable the site")
        
        return True
    
    def run_tests(self) -> bool:
        """Run basic tests to ensure everything works"""
        print("\n🧪 Running deployment tests...")
        
        try:
            # Test imports
            import app
            print("✅ App imports successfully")
            
            # Test configuration
            from config import config
            print("✅ Configuration loaded")
            
            # Test cache manager
            from cache_manager import search_cache
            print("✅ Cache manager working")
            
            # Test async search engine
            from async_search_engine import AsyncSearchEngine
            print("✅ Async search engine available")
            
            return True
        except Exception as e:
            print(f"❌ Test failed: {e}")
            return False
    
    def create_backup_script(self) -> bool:
        """Create backup script"""
        print("\n💾 Creating backup script...")
        
        backup_script = """#!/bin/bash
# PrivSearch Backup Script

BACKUP_DIR="/backups/privsearch"
DATE=$(date +%Y%m%d_%H%M%S)
PROJECT_DIR="/path/to/privsearch"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup application files
tar -czf $BACKUP_DIR/privsearch_app_$DATE.tar.gz -C $PROJECT_DIR \\
    --exclude='venv' \\
    --exclude='__pycache__' \\
    --exclude='*.pyc' \\
    --exclude='logs' \\
    --exclude='.git' \\
    .

# Backup logs
tar -czf $BACKUP_DIR/privsearch_logs_$DATE.tar.gz -C $PROJECT_DIR logs/

# Backup configuration
cp $PROJECT_DIR/.env $BACKUP_DIR/env_$DATE.backup

# Clean old backups (keep last 7 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
find $BACKUP_DIR -name "*.backup" -mtime +7 -delete

echo "Backup completed: $DATE"
"""
        
        backup_file = self.project_root / 'backup.sh'
        with open(backup_file, 'w') as f:
            f.write(backup_script)
        
        # Make executable
        os.chmod(backup_file, 0o755)
        print("✅ Backup script created")
        
        return True
    
    def deploy(self) -> bool:
        """Run full deployment process"""
        print("🚀 Starting PrivSearch deployment...")
        print("=" * 50)
        
        steps = [
            ("Checking requirements", self.check_requirements),
            ("Installing dependencies", self.install_dependencies),
            ("Setting up directories", self.setup_directories),
            ("Setting up environment", self.setup_environment),
            ("Creating Gunicorn config", self.create_gunicorn_config),
            ("Creating Nginx config", self.create_nginx_config),
            ("Creating systemd service", self.create_systemd_service),
            ("Creating backup script", self.create_backup_script),
            ("Running tests", self.run_tests)
        ]
        
        for step_name, step_func in steps:
            print(f"\n📋 {step_name}...")
            if not step_func():
                print(f"❌ Deployment failed at: {step_name}")
                return False
        
        print("\n" + "=" * 50)
        print("🎉 Deployment completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit .env file with your production settings")
        print("2. Configure your domain in nginx.conf")
        print("3. Copy nginx.conf to /etc/nginx/sites-available/")
        print("4. Enable the site: sudo ln -s /etc/nginx/sites-available/privsearch /etc/nginx/sites-enabled/")
        print("5. Test nginx config: sudo nginx -t")
        print("6. Reload nginx: sudo systemctl reload nginx")
        print("7. Start the service: sudo systemctl start privsearch")
        print("8. Enable auto-start: sudo systemctl enable privsearch")
        print("\n🔍 Monitor with: sudo systemctl status privsearch")
        print("📊 View logs: sudo journalctl -u privsearch -f")
        
        return True

def main():
    """Main deployment function"""
    deployer = PrivSearchDeployer()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--help':
        print("PrivSearch Deployment Script")
        print("Usage: python deploy.py [--help]")
        print("\nThis script will:")
        print("- Check system requirements")
        print("- Install dependencies")
        print("- Setup production configuration")
        print("- Create systemd service")
        print("- Create nginx configuration")
        print("- Run basic tests")
        return
    
    success = deployer.deploy()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
