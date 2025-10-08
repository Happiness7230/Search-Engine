import logging
import os
import json
from datetime import datetime
from typing import Dict, Any, Optional

class SearchLogger:
    """
    Privacy-focused logging system for search operations
    """
    
    def __init__(self, log_level: str = "INFO", enable_file_logging: bool = False):
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        self.enable_file_logging = enable_file_logging
        self.setup_logger()
    
    def setup_logger(self):
        """Setup logging configuration"""
        # Create logger
        self.logger = logging.getLogger('privsearch')
        self.logger.setLevel(self.log_level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.log_level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler (if enabled)
        if self.enable_file_logging:
            log_dir = "logs"
            if not os.path.exists(log_dir):
                os.makedirs(log_dir)
            
            file_handler = logging.FileHandler(
                os.path.join(log_dir, f"privsearch_{datetime.now().strftime('%Y%m%d')}.log")
            )
            file_handler.setLevel(self.log_level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def log_search_request(self, query: str, client_ip: str, user_agent: str = None, 
                          max_results: int = 10, categorize: bool = False):
        """Log search request (privacy-safe)"""
        # Hash query for privacy (don't log actual query)
        query_hash = hash(query) % 1000000  # Simple hash for tracking
        
        log_data = {
            'event': 'search_request',
            'query_hash': query_hash,
            'query_length': len(query),
            'client_ip': client_ip,
            'max_results': max_results,
            'categorize': categorize,
            'timestamp': datetime.now().isoformat()
        }
        
        if user_agent:
            log_data['user_agent'] = user_agent
        
        self.logger.info(f"Search request: {json.dumps(log_data)}")
    
    def log_search_response(self, query_hash: int, total_results: int, 
                           search_time: float, engines_used: list, 
                           cache_hit: bool = False):
        """Log search response"""
        log_data = {
            'event': 'search_response',
            'query_hash': query_hash,
            'total_results': total_results,
            'search_time_seconds': round(search_time, 2),
            'engines_used': engines_used,
            'cache_hit': cache_hit,
            'timestamp': datetime.now().isoformat()
        }
        
        self.logger.info(f"Search response: {json.dumps(log_data)}")
    
    def log_error(self, error_type: str, error_message: str, 
                  client_ip: str = None, query_hash: int = None):
        """Log errors"""
        log_data = {
            'event': 'error',
            'error_type': error_type,
            'error_message': error_message,
            'timestamp': datetime.now().isoformat()
        }
        
        if client_ip:
            log_data['client_ip'] = client_ip
        if query_hash:
            log_data['query_hash'] = query_hash
        
        self.logger.error(f"Error occurred: {json.dumps(log_data)}")
    
    def log_performance(self, operation: str, duration: float, 
                       details: Dict[str, Any] = None):
        """Log performance metrics"""
        log_data = {
            'event': 'performance',
            'operation': operation,
            'duration_seconds': round(duration, 3),
            'timestamp': datetime.now().isoformat()
        }
        
        if details:
            log_data.update(details)
        
        self.logger.info(f"Performance: {json.dumps(log_data)}")
    
    def log_cache_operation(self, operation: str, cache_key: str = None, 
                           cache_size: int = None, hit_rate: float = None):
        """Log cache operations"""
        log_data = {
            'event': 'cache_operation',
            'operation': operation,
            'timestamp': datetime.now().isoformat()
        }
        
        if cache_key:
            # Only log first 8 characters for privacy
            log_data['cache_key'] = cache_key[:8] + '...'
        if cache_size is not None:
            log_data['cache_size'] = cache_size
        if hit_rate is not None:
            log_data['hit_rate'] = round(hit_rate, 2)
        
        self.logger.info(f"Cache operation: {json.dumps(log_data)}")
    
    def log_rate_limit(self, client_ip: str, requests_count: int, 
                      window_seconds: int, blocked: bool = False):
        """Log rate limiting events"""
        log_data = {
            'event': 'rate_limit',
            'client_ip': client_ip,
            'requests_count': requests_count,
            'window_seconds': window_seconds,
            'blocked': blocked,
            'timestamp': datetime.now().isoformat()
        }
        
        level = logging.WARNING if blocked else logging.INFO
        self.logger.log(level, f"Rate limit: {json.dumps(log_data)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get logging statistics"""
        return {
            'log_level': self.log_level,
            'file_logging_enabled': self.enable_file_logging,
            'logger_name': self.logger.name,
            'handlers_count': len(self.logger.handlers)
        }

# Global logger instance
search_logger = SearchLogger(
    log_level=os.getenv('LOG_LEVEL', 'INFO'),
    enable_file_logging=os.getenv('ENABLE_FILE_LOGGING', 'False').lower() == 'true'
)

# Convenience functions
def log_search_request(query: str, client_ip: str, **kwargs):
    search_logger.log_search_request(query, client_ip, **kwargs)

def log_search_response(query_hash: int, total_results: int, search_time: float, 
                       engines_used: list, **kwargs):
    search_logger.log_search_response(query_hash, total_results, search_time, 
                                     engines_used, **kwargs)

def log_error(error_type: str, error_message: str, **kwargs):
    search_logger.log_error(error_type, error_message, **kwargs)

def log_performance(operation: str, duration: float, **kwargs):
    search_logger.log_performance(operation, duration, **kwargs)

def log_cache_operation(operation: str, **kwargs):
    search_logger.log_cache_operation(operation, **kwargs)

def log_rate_limit(client_ip: str, requests_count: int, window_seconds: int, **kwargs):
    search_logger.log_rate_limit(client_ip, requests_count, window_seconds, **kwargs)

if __name__ == "__main__":
    # Test logging
    logger = SearchLogger(enable_file_logging=True)
    
    # Test various log types
    logger.log_search_request("test query", "127.0.0.1", max_results=10)
    logger.log_search_response(123456, 5, 1.23, ["DuckDuckGo", "Bing"], cache_hit=False)
    logger.log_error("TestError", "This is a test error")
    logger.log_performance("test_operation", 0.5, {"test_param": "value"})
    logger.log_cache_operation("get", cache_size=100, hit_rate=75.5)
    logger.log_rate_limit("127.0.0.1", 5, 60, blocked=False)
    
    print("Logging test completed. Check console and logs/ directory.")

