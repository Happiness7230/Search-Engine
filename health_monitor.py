import time
import psutil
import os
import requests
from typing import Dict, List, Any
from datetime import datetime, timedelta
import threading
import json

class HealthMonitor:
    """
    Comprehensive health monitoring system for PrivSearch
    """
    
    def __init__(self):
        self.start_time = time.time()
        self.health_checks = {}
        self.alert_thresholds = {
            'cpu_percent': 80.0,
            'memory_percent': 85.0,
            'disk_percent': 90.0,
            'response_time': 5.0,
            'error_rate': 0.1,  # 10%
            'cache_hit_rate': 0.3  # Below 30% is concerning
        }
        self.alerts = []
        self.metrics_history = []
        self.max_history = 1000
        
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get current system metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Network I/O
            network = psutil.net_io_counters()
            
            # Process info
            process = psutil.Process()
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu': {
                    'percent': cpu_percent,
                    'count': psutil.cpu_count(),
                    'load_avg': os.getloadavg() if hasattr(os, 'getloadavg') else [0, 0, 0]
                },
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'percent': memory.percent,
                    'used': memory.used
                },
                'disk': {
                    'total': disk.total,
                    'used': disk.used,
                    'free': disk.free,
                    'percent': (disk.used / disk.total) * 100
                },
                'network': {
                    'bytes_sent': network.bytes_sent,
                    'bytes_recv': network.bytes_recv,
                    'packets_sent': network.packets_sent,
                    'packets_recv': network.packets_recv
                },
                'process': {
                    'pid': process.pid,
                    'memory_percent': process.memory_percent(),
                    'cpu_percent': process.cpu_percent(),
                    'num_threads': process.num_threads(),
                    'create_time': process.create_time()
                },
                'uptime': time.time() - self.start_time
            }
        except Exception as e:
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'uptime': time.time() - self.start_time
            }
    
    def check_search_engines(self) -> Dict[str, Any]:
        """Check availability of search engines"""
        engines = {
            'duckduckgo': {'url': 'https://duckduckgo.com', 'timeout': 5},
            'bing': {'url': 'https://www.bing.com', 'timeout': 5},
            'brave': {'url': 'https://search.brave.com', 'timeout': 5}
        }
        
        results = {}
        for engine, config in engines.items():
            try:
                start_time = time.time()
                response = requests.get(config['url'], timeout=config['timeout'])
                response_time = time.time() - start_time
                
                results[engine] = {
                    'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'last_check': datetime.now().isoformat()
                }
            except Exception as e:
                results[engine] = {
                    'status': 'unreachable',
                    'error': str(e),
                    'last_check': datetime.now().isoformat()
                }
        
        return results
    
    def check_database_health(self) -> Dict[str, Any]:
        """Check database/cache health"""
        try:
            from cache_manager import search_cache
            
            cache_stats = search_cache.get_stats()
            cache_info = search_cache.get_cache_info()
            
            return {
                'cache': {
                    'status': 'healthy',
                    'size': cache_stats.get('cache_size', 0),
                    'hit_rate': cache_stats.get('hit_rate_percent', 0),
                    'memory_usage': cache_info.get('memory_usage_mb', 0),
                    'last_check': datetime.now().isoformat()
                }
            }
        except Exception as e:
            return {
                'cache': {
                    'status': 'error',
                    'error': str(e),
                    'last_check': datetime.now().isoformat()
                }
            }
    
    def check_api_endpoints(self) -> Dict[str, Any]:
        """Check API endpoint health"""
        endpoints = [
            '/test',
            '/stats',
            '/suggestions',
            '/examples',
            '/trending'
        ]
        
        results = {}
        base_url = 'http://localhost:5000'
        
        for endpoint in endpoints:
            try:
                start_time = time.time()
                response = requests.get(f"{base_url}{endpoint}", timeout=3)
                response_time = time.time() - start_time
                
                results[endpoint] = {
                    'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'last_check': datetime.now().isoformat()
                }
            except Exception as e:
                results[endpoint] = {
                    'status': 'unreachable',
                    'error': str(e),
                    'last_check': datetime.now().isoformat()
                }
        
        return results
    
    def generate_health_report(self) -> Dict[str, Any]:
        """Generate comprehensive health report"""
        system_metrics = self.get_system_metrics()
        search_engines = self.check_search_engines()
        database_health = self.check_database_health()
        api_endpoints = self.check_api_endpoints()
        
        # Calculate overall health score
        health_score = self.calculate_health_score(system_metrics, search_engines, database_health, api_endpoints)
        
        # Check for alerts
        alerts = self.check_alerts(system_metrics, search_engines, database_health, api_endpoints)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'healthy' if health_score > 80 else 'warning' if health_score > 60 else 'critical',
            'health_score': health_score,
            'system': system_metrics,
            'search_engines': search_engines,
            'database': database_health,
            'api_endpoints': api_endpoints,
            'alerts': alerts,
            'uptime_seconds': time.time() - self.start_time
        }
    
    def calculate_health_score(self, system: Dict, engines: Dict, database: Dict, api: Dict) -> float:
        """Calculate overall health score (0-100)"""
        score = 100.0
        
        # System metrics (40% weight)
        if 'cpu' in system:
            if system['cpu']['percent'] > self.alert_thresholds['cpu_percent']:
                score -= 20
            elif system['cpu']['percent'] > self.alert_thresholds['cpu_percent'] * 0.8:
                score -= 10
        
        if 'memory' in system:
            if system['memory']['percent'] > self.alert_thresholds['memory_percent']:
                score -= 20
            elif system['memory']['percent'] > self.alert_thresholds['memory_percent'] * 0.8:
                score -= 10
        
        # Search engines (30% weight)
        healthy_engines = sum(1 for engine in engines.values() if engine.get('status') == 'healthy')
        total_engines = len(engines)
        if total_engines > 0:
            engine_health = healthy_engines / total_engines
            if engine_health < 0.5:
                score -= 30
            elif engine_health < 0.8:
                score -= 15
        
        # Database/Cache (20% weight)
        if 'cache' in database:
            if database['cache']['status'] != 'healthy':
                score -= 20
            elif database['cache'].get('hit_rate', 0) < self.alert_thresholds['cache_hit_rate'] * 100:
                score -= 10
        
        # API endpoints (10% weight)
        healthy_endpoints = sum(1 for endpoint in api.values() if endpoint.get('status') == 'healthy')
        total_endpoints = len(api)
        if total_endpoints > 0:
            api_health = healthy_endpoints / total_endpoints
            if api_health < 0.8:
                score -= 10
        
        return max(0, min(100, score))
    
    def check_alerts(self, system: Dict, engines: Dict, database: Dict, api: Dict) -> List[Dict[str, Any]]:
        """Check for alert conditions"""
        alerts = []
        
        # System alerts
        if 'cpu' in system and system['cpu']['percent'] > self.alert_thresholds['cpu_percent']:
            alerts.append({
                'type': 'warning',
                'component': 'system',
                'message': f"High CPU usage: {system['cpu']['percent']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        if 'memory' in system and system['memory']['percent'] > self.alert_thresholds['memory_percent']:
            alerts.append({
                'type': 'warning',
                'component': 'system',
                'message': f"High memory usage: {system['memory']['percent']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        # Search engine alerts
        for engine_name, engine_status in engines.items():
            if engine_status.get('status') == 'unreachable':
                alerts.append({
                    'type': 'error',
                    'component': 'search_engine',
                    'message': f"Search engine {engine_name} is unreachable",
                    'timestamp': datetime.now().isoformat()
                })
        
        # Cache alerts
        if 'cache' in database:
            cache_hit_rate = database['cache'].get('hit_rate', 0)
            if cache_hit_rate < self.alert_thresholds['cache_hit_rate'] * 100:
                alerts.append({
                    'type': 'warning',
                    'component': 'cache',
                    'message': f"Low cache hit rate: {cache_hit_rate:.1f}%",
                    'timestamp': datetime.now().isoformat()
                })
        
        return alerts
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary for dashboard"""
        report = self.generate_health_report()
        
        return {
            'health_score': report['health_score'],
            'status': report['overall_status'],
            'uptime_hours': report['uptime_seconds'] / 3600,
            'cpu_percent': report['system'].get('cpu', {}).get('percent', 0),
            'memory_percent': report['system'].get('memory', {}).get('percent', 0),
            'cache_hit_rate': report['database'].get('cache', {}).get('hit_rate', 0),
            'active_alerts': len(report['alerts']),
            'healthy_engines': sum(1 for e in report['search_engines'].values() if e.get('status') == 'healthy'),
            'total_engines': len(report['search_engines']),
            'last_check': datetime.now().isoformat()
        }


# Global health monitor instance
health_monitor = HealthMonitor()

# Example usage
if __name__ == "__main__":
    monitor = HealthMonitor()
    
    # Generate health report
    report = monitor.generate_health_report()
    print("Health Report:")
    print(f"Overall Status: {report['overall_status']}")
    print(f"Health Score: {report['health_score']:.1f}/100")
    print(f"Uptime: {report['uptime_seconds']:.1f} seconds")
    print(f"Active Alerts: {len(report['alerts'])}")
    
    # Print system metrics
    system = report['system']
    if 'cpu' in system:
        print(f"CPU Usage: {system['cpu']['percent']:.1f}%")
    if 'memory' in system:
        print(f"Memory Usage: {system['memory']['percent']:.1f}%")
    
    # Print search engine status
    print("\nSearch Engines:")
    for engine, status in report['search_engines'].items():
        print(f"  {engine}: {status['status']}")
    
    # Print alerts
    if report['alerts']:
        print("\nAlerts:")
        for alert in report['alerts']:
            print(f"  [{alert['type'].upper()}] {alert['message']}")
