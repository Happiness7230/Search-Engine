import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import statistics

class AnalyticsDashboard:
    """
    Comprehensive analytics and reporting system for PrivSearch
    """
    
    def __init__(self):
        self.search_analytics = {
            'total_searches': 0,
            'unique_queries': set(),
            'query_frequency': Counter(),
            'search_intents': Counter(),
            'result_counts': [],
            'search_times': [],
            'cache_hits': 0,
            'cache_misses': 0,
            'error_count': 0,
            'user_sessions': defaultdict(list),
            'hourly_stats': defaultdict(int),
            'daily_stats': defaultdict(int),
            'engine_usage': Counter(),
            'filter_usage': Counter(),
            'category_distribution': Counter()
        }
        
        self.performance_metrics = {
            'response_times': [],
            'concurrent_users': 0,
            'peak_concurrent_users': 0,
            'throughput_per_minute': 0,
            'error_rates': [],
            'cache_performance': []
        }
        
        self.user_behavior = {
            'session_durations': [],
            'queries_per_session': [],
            'result_clicks': 0,
            'filter_usage': Counter(),
            'advanced_search_usage': 0,
            'basic_search_usage': 0
        }
        
        self.start_time = time.time()
    
    def record_search(self, query: str, intent: str, results_count: int, 
                     search_time: float, engines_used: List[str], 
                     cache_hit: bool, user_ip: str = None, filters: Dict = None):
        """Record a search event"""
        timestamp = datetime.now()
        
        # Basic analytics
        self.search_analytics['total_searches'] += 1
        self.search_analytics['unique_queries'].add(query.lower())
        self.search_analytics['query_frequency'][query.lower()] += 1
        self.search_analytics['search_intents'][intent] += 1
        self.search_analytics['result_counts'].append(results_count)
        self.search_analytics['search_times'].append(search_time)
        
        if cache_hit:
            self.search_analytics['cache_hits'] += 1
        else:
            self.search_analytics['cache_misses'] += 1
        
        # Engine usage
        for engine in engines_used:
            self.search_analytics['engine_usage'][engine] += 1
        
        # Time-based analytics
        hour_key = timestamp.strftime('%Y-%m-%d %H:00')
        day_key = timestamp.strftime('%Y-%m-%d')
        self.search_analytics['hourly_stats'][hour_key] += 1
        self.search_analytics['daily_stats'][day_key] += 1
        
        # User session tracking
        if user_ip:
            self.search_analytics['user_sessions'][user_ip].append({
                'timestamp': timestamp.isoformat(),
                'query': query,
                'results_count': results_count,
                'search_time': search_time
            })
        
        # Filter usage
        if filters:
            for filter_type, filter_value in filters.items():
                self.search_analytics['filter_usage'][f"{filter_type}:{filter_value}"] += 1
    
    def record_error(self, error_type: str, error_message: str, user_ip: str = None):
        """Record an error event"""
        self.search_analytics['error_count'] += 1
        self.performance_metrics['error_rates'].append({
            'timestamp': datetime.now().isoformat(),
            'type': error_type,
            'message': error_message,
            'user_ip': user_ip
        })
    
    def record_performance(self, response_time: float, concurrent_users: int = None):
        """Record performance metrics"""
        self.performance_metrics['response_times'].append(response_time)
        
        if concurrent_users is not None:
            self.performance_metrics['concurrent_users'] = concurrent_users
            if concurrent_users > self.performance_metrics['peak_concurrent_users']:
                self.performance_metrics['peak_concurrent_users'] = concurrent_users
    
    def record_user_behavior(self, session_duration: float = None, 
                           queries_count: int = None, result_clicked: bool = False,
                           used_advanced_search: bool = False, used_filters: List[str] = None):
        """Record user behavior metrics"""
        if session_duration is not None:
            self.user_behavior['session_durations'].append(session_duration)
        
        if queries_count is not None:
            self.user_behavior['queries_per_session'].append(queries_count)
        
        if result_clicked:
            self.user_behavior['result_clicks'] += 1
        
        if used_advanced_search:
            self.user_behavior['advanced_search_usage'] += 1
        else:
            self.user_behavior['basic_search_usage'] += 1
        
        if used_filters:
            for filter_type in used_filters:
                self.user_behavior['filter_usage'][filter_type] += 1
    
    def get_search_analytics(self, time_range: str = '24h') -> Dict[str, Any]:
        """Get search analytics for specified time range"""
        now = datetime.now()
        
        if time_range == '1h':
            cutoff = now - timedelta(hours=1)
        elif time_range == '24h':
            cutoff = now - timedelta(hours=24)
        elif time_range == '7d':
            cutoff = now - timedelta(days=7)
        elif time_range == '30d':
            cutoff = now - timedelta(days=30)
        else:
            cutoff = now - timedelta(hours=24)  # Default to 24h
        
        # Filter recent data
        recent_searches = [
            session for sessions in self.search_analytics['user_sessions'].values()
            for session in sessions
            if datetime.fromisoformat(session['timestamp']) >= cutoff
        ]
        
        # Calculate metrics
        total_searches = len(recent_searches)
        unique_queries = len(set(session['query'].lower() for session in recent_searches))
        avg_results = statistics.mean([s['results_count'] for s in recent_searches]) if recent_searches else 0
        avg_search_time = statistics.mean([s['search_time'] for s in recent_searches]) if recent_searches else 0
        
        # Cache hit rate
        total_cache_requests = self.search_analytics['cache_hits'] + self.search_analytics['cache_misses']
        cache_hit_rate = (self.search_analytics['cache_hits'] / total_cache_requests * 100) if total_cache_requests > 0 else 0
        
        # Top queries
        recent_query_freq = Counter()
        for session in recent_searches:
            recent_query_freq[session['query'].lower()] += 1
        
        return {
            'time_range': time_range,
            'total_searches': total_searches,
            'unique_queries': unique_queries,
            'average_results_per_search': round(avg_results, 2),
            'average_search_time': round(avg_search_time, 3),
            'cache_hit_rate': round(cache_hit_rate, 2),
            'error_rate': round((self.search_analytics['error_count'] / max(total_searches, 1)) * 100, 2),
            'top_queries': recent_query_freq.most_common(10),
            'search_intents': dict(self.search_analytics['search_intents'].most_common(5)),
            'engine_usage': dict(self.search_analytics['engine_usage'].most_common()),
            'filter_usage': dict(self.search_analytics['filter_usage'].most_common(10)),
            'hourly_distribution': dict(self.search_analytics['hourly_stats']),
            'daily_distribution': dict(self.search_analytics['daily_stats'])
        }
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        response_times = self.performance_metrics['response_times']
        
        return {
            'average_response_time': round(statistics.mean(response_times), 3) if response_times else 0,
            'median_response_time': round(statistics.median(response_times), 3) if response_times else 0,
            'p95_response_time': round(statistics.quantiles(response_times, n=20)[18], 3) if len(response_times) > 20 else 0,
            'p99_response_time': round(statistics.quantiles(response_times, n=100)[98], 3) if len(response_times) > 100 else 0,
            'current_concurrent_users': self.performance_metrics['concurrent_users'],
            'peak_concurrent_users': self.performance_metrics['peak_concurrent_users'],
            'throughput_per_minute': self.performance_metrics['throughput_per_minute'],
            'error_count': len(self.performance_metrics['error_rates']),
            'uptime_hours': round((time.time() - self.start_time) / 3600, 2)
        }
    
    def get_user_behavior_analytics(self) -> Dict[str, Any]:
        """Get user behavior analytics"""
        session_durations = self.user_behavior['session_durations']
        queries_per_session = self.user_behavior['queries_per_session']
        
        return {
            'total_sessions': len(session_durations),
            'average_session_duration': round(statistics.mean(session_durations), 2) if session_durations else 0,
            'average_queries_per_session': round(statistics.mean(queries_per_session), 2) if queries_per_session else 0,
            'result_click_rate': round((self.user_behavior['result_clicks'] / max(self.search_analytics['total_searches'], 1)) * 100, 2),
            'advanced_search_usage_rate': round((self.user_behavior['advanced_search_usage'] / max(self.search_analytics['total_searches'], 1)) * 100, 2),
            'filter_usage': dict(self.user_behavior['filter_usage'].most_common(10)),
            'search_type_distribution': {
                'basic_search': self.user_behavior['basic_search_usage'],
                'advanced_search': self.user_behavior['advanced_search_usage']
            }
        }
    
    def get_trending_analytics(self) -> Dict[str, Any]:
        """Get trending analytics"""
        # Recent trending queries (last 24 hours)
        now = datetime.now()
        cutoff = now - timedelta(hours=24)
        
        recent_queries = []
        for sessions in self.search_analytics['user_sessions'].values():
            for session in sessions:
                if datetime.fromisoformat(session['timestamp']) >= cutoff:
                    recent_queries.append(session['query'].lower())
        
        trending_queries = Counter(recent_queries).most_common(20)
        
        # Growth metrics
        current_hour = now.strftime('%Y-%m-%d %H:00')
        previous_hour = (now - timedelta(hours=1)).strftime('%Y-%m-%d %H:00')
        
        current_searches = self.search_analytics['hourly_stats'].get(current_hour, 0)
        previous_searches = self.search_analytics['hourly_stats'].get(previous_hour, 0)
        
        growth_rate = 0
        if previous_searches > 0:
            growth_rate = ((current_searches - previous_searches) / previous_searches) * 100
        
        return {
            'trending_queries': trending_queries,
            'hourly_growth_rate': round(growth_rate, 2),
            'peak_hour': max(self.search_analytics['hourly_stats'].items(), key=lambda x: x[1])[0] if self.search_analytics['hourly_stats'] else None,
            'search_volume_trend': dict(list(self.search_analytics['hourly_stats'].items())[-24:])  # Last 24 hours
        }
    
    def get_comprehensive_report(self) -> Dict[str, Any]:
        """Get comprehensive analytics report"""
        return {
            'timestamp': datetime.now().isoformat(),
            'search_analytics': self.get_search_analytics('24h'),
            'performance_metrics': self.get_performance_metrics(),
            'user_behavior': self.get_user_behavior_analytics(),
            'trending': self.get_trending_analytics(),
            'system_health': {
                'total_searches': self.search_analytics['total_searches'],
                'unique_queries': len(self.search_analytics['unique_queries']),
                'error_count': self.search_analytics['error_count'],
                'uptime_hours': round((time.time() - self.start_time) / 3600, 2)
            }
        }
    
    def export_data(self, format: str = 'json') -> str:
        """Export analytics data"""
        if format == 'json':
            return json.dumps(self.get_comprehensive_report(), indent=2)
        elif format == 'csv':
            # Simple CSV export for key metrics
            report = self.get_comprehensive_report()
            csv_data = []
            csv_data.append("Metric,Value")
            csv_data.append(f"Total Searches,{report['search_analytics']['total_searches']}")
            csv_data.append(f"Unique Queries,{report['search_analytics']['unique_queries']}")
            csv_data.append(f"Average Search Time,{report['search_analytics']['average_search_time']}")
            csv_data.append(f"Cache Hit Rate,{report['search_analytics']['cache_hit_rate']}")
            csv_data.append(f"Error Rate,{report['search_analytics']['error_rate']}")
            return "\n".join(csv_data)
        else:
            return "Unsupported format"


# Global analytics instance
analytics_dashboard = AnalyticsDashboard()

# Example usage
if __name__ == "__main__":
    dashboard = AnalyticsDashboard()
    
    # Simulate some data
    dashboard.record_search("python tutorial", "how_to", 15, 1.2, ["DuckDuckGo", "Bing"], True)
    dashboard.record_search("machine learning", "academic", 25, 2.1, ["DuckDuckGo"], False)
    dashboard.record_performance(1.5, 5)
    dashboard.record_user_behavior(300, 3, True, True, ["domain_category", "file_type"])
    
    # Generate reports
    print("Search Analytics:")
    search_analytics = dashboard.get_search_analytics()
    print(f"Total searches: {search_analytics['total_searches']}")
    print(f"Average search time: {search_analytics['average_search_time']}s")
    print(f"Cache hit rate: {search_analytics['cache_hit_rate']}%")
    
    print("\nPerformance Metrics:")
    performance = dashboard.get_performance_metrics()
    print(f"Average response time: {performance['average_response_time']}s")
    print(f"Peak concurrent users: {performance['peak_concurrent_users']}")
    
    print("\nUser Behavior:")
    behavior = dashboard.get_user_behavior_analytics()
    print(f"Average session duration: {behavior['average_session_duration']}s")
    print(f"Advanced search usage: {behavior['advanced_search_usage_rate']}%")
