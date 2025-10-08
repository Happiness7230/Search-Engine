#!/usr/bin/env python3
"""
Production startup script for PrivSearch
"""

import os
import sys
import subprocess
import signal
import time
from pathlib import Path

class PrivSearchProduction:
    """
    Production startup manager for PrivSearch
    """
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.pid_file = self.project_root / 'privsearch.pid'
        self.log_dir = self.project_root / 'logs'
        self.gunicorn_config = self.project_root / 'gunicorn.conf.py'
        
    def check_environment(self):
        """Check production environment"""
        print("🔍 Checking production environment...")
        
        # Check if .env exists
        env_file = self.project_root / '.env'
        if not env_file.exists():
            print("❌ .env file not found. Please run 'python deploy.py' first.")
            return False
        
        # Check if gunicorn config exists
        if not self.gunicorn_config.exists():
            print("❌ Gunicorn config not found. Please run 'python deploy.py' first.")
            return False
        
        # Check if logs directory exists
        if not self.log_dir.exists():
            self.log_dir.mkdir(exist_ok=True)
            print("✅ Created logs directory")
        
        print("✅ Environment check passed")
        return True
    
    def start_gunicorn(self):
        """Start Gunicorn server"""
        print("🚀 Starting PrivSearch with Gunicorn...")
        
        # Check if already running
        if self.pid_file.exists():
            try:
                with open(self.pid_file, 'r') as f:
                    pid = int(f.read().strip())
                os.kill(pid, 0)  # Check if process exists
                print(f"⚠️  PrivSearch already running with PID {pid}")
                return True
            except (OSError, ValueError):
                # Process doesn't exist, remove stale PID file
                self.pid_file.unlink()
        
        # Start Gunicorn
        cmd = [
            sys.executable, '-m', 'gunicorn',
            '--config', str(self.gunicorn_config),
            'app:app'
        ]
        
        try:
            # Start in background
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=str(self.project_root)
            )
            
            # Wait a moment and check if it started
            time.sleep(2)
            if process.poll() is None:
                print(f"✅ PrivSearch started with PID {process.pid}")
                
                # Save PID
                with open(self.pid_file, 'w') as f:
                    f.write(str(process.pid))
                
                return True
            else:
                print("❌ Failed to start PrivSearch")
                return False
                
        except Exception as e:
            print(f"❌ Error starting PrivSearch: {e}")
            return False
    
    def stop_gunicorn(self):
        """Stop Gunicorn server"""
        print("🛑 Stopping PrivSearch...")
        
        if not self.pid_file.exists():
            print("⚠️  No PID file found. PrivSearch may not be running.")
            return True
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # Send SIGTERM
            os.kill(pid, signal.SIGTERM)
            
            # Wait for graceful shutdown
            for i in range(10):
                try:
                    os.kill(pid, 0)
                    time.sleep(1)
                except OSError:
                    break
            
            # Force kill if still running
            try:
                os.kill(pid, 0)
                os.kill(pid, signal.SIGKILL)
                print("⚠️  Force killed PrivSearch")
            except OSError:
                pass
            
            # Remove PID file
            self.pid_file.unlink()
            print("✅ PrivSearch stopped")
            return True
            
        except (OSError, ValueError) as e:
            print(f"❌ Error stopping PrivSearch: {e}")
            return False
    
    def restart_gunicorn(self):
        """Restart Gunicorn server"""
        print("🔄 Restarting PrivSearch...")
        
        if self.stop_gunicorn():
            time.sleep(2)
            return self.start_gunicorn()
        return False
    
    def status(self):
        """Check server status"""
        print("📊 Checking PrivSearch status...")
        
        if not self.pid_file.exists():
            print("❌ PrivSearch is not running")
            return False
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            os.kill(pid, 0)  # Check if process exists
            print(f"✅ PrivSearch is running with PID {pid}")
            
            # Check if responding
            try:
                import requests
                response = requests.get('http://localhost:5000/test', timeout=5)
                if response.status_code == 200:
                    print("✅ PrivSearch is responding to requests")
                else:
                    print("⚠️  PrivSearch is running but not responding properly")
            except Exception as e:
                print(f"⚠️  Cannot check response: {e}")
            
            return True
            
        except (OSError, ValueError):
            print("❌ PrivSearch is not running (stale PID file)")
            self.pid_file.unlink()
            return False
    
    def logs(self, lines=50):
        """Show recent logs"""
        print(f"📋 Showing last {lines} lines of logs...")
        
        access_log = self.log_dir / 'access.log'
        error_log = self.log_dir / 'error.log'
        
        if access_log.exists():
            print("\n🔍 Access Log:")
            subprocess.run(['tail', '-n', str(lines), str(access_log)])
        
        if error_log.exists():
            print("\n❌ Error Log:")
            subprocess.run(['tail', '-n', str(lines), str(error_log)])
    
    def health_check(self):
        """Run health check"""
        print("🏥 Running health check...")
        
        try:
            import requests
            response = requests.get('http://localhost:5000/health', timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Health Status: {data.get('overall_status', 'unknown')}")
                print(f"📊 Health Score: {data.get('health_score', 0)}/100")
                print(f"⏱️  Uptime: {data.get('uptime_seconds', 0):.1f} seconds")
                
                if data.get('alerts'):
                    print(f"⚠️  Active Alerts: {len(data['alerts'])}")
                    for alert in data['alerts'][:3]:  # Show first 3 alerts
                        print(f"   - {alert['message']}")
                else:
                    print("✅ No active alerts")
                
                return True
            else:
                print(f"❌ Health check failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("PrivSearch Production Manager")
        print("Usage: python start_production.py <command>")
        print("\nCommands:")
        print("  start     - Start PrivSearch")
        print("  stop      - Stop PrivSearch")
        print("  restart   - Restart PrivSearch")
        print("  status    - Check status")
        print("  logs      - Show logs")
        print("  health    - Run health check")
        return
    
    manager = PrivSearchProduction()
    command = sys.argv[1].lower()
    
    if command == 'start':
        if manager.check_environment():
            manager.start_gunicorn()
    elif command == 'stop':
        manager.stop_gunicorn()
    elif command == 'restart':
        manager.restart_gunicorn()
    elif command == 'status':
        manager.status()
    elif command == 'logs':
        lines = int(sys.argv[2]) if len(sys.argv) > 2 else 50
        manager.logs(lines)
    elif command == 'health':
        manager.health_check()
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()
