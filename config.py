import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # Flask settings
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Search engine API keys
    BING_API_KEY = os.getenv('BING_API_KEY')
    BRAVE_API_KEY = os.getenv('BRAVE_API_KEY')
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GOOGLE_CSE_ID = os.getenv('GOOGLE_CSE_ID')
    
    # Cache settings
    CACHE_TTL = int(os.getenv('CACHE_TTL', 600))  # 10 minutes
    CACHE_MAX_SIZE = int(os.getenv('CACHE_MAX_SIZE', 1000))
    
    # Rate limiting
    RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 60))  # seconds
    MAX_REQUESTS_PER_WINDOW = int(os.getenv('MAX_REQUESTS_PER_WINDOW', 10))
    
    # Search settings
    DEFAULT_MAX_RESULTS = int(os.getenv('DEFAULT_MAX_RESULTS', 10))
    MAX_MAX_RESULTS = int(os.getenv('MAX_MAX_RESULTS', 100))
    
    # Privacy settings
    ENABLE_QUERY_LOGGING = os.getenv('ENABLE_QUERY_LOGGING', 'False').lower() == 'true'
    ENABLE_ANALYTICS = os.getenv('ENABLE_ANALYTICS', 'False').lower() == 'true'
    
    # Performance settings
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 10))  # seconds
    MAX_CONCURRENT_REQUESTS = int(os.getenv('MAX_CONCURRENT_REQUESTS', 5))
    
    # Security settings
    ENABLE_HTTPS = os.getenv('ENABLE_HTTPS', 'False').lower() == 'true'
    ALLOWED_ORIGINS = os.getenv('ALLOWED_ORIGINS', '*').split(',')
    
    @classmethod
    def get_available_engines(cls):
        """Get list of available search engines based on API keys"""
        engines = ['DuckDuckGo']  # Always available
        
        if cls.BING_API_KEY:
            engines.append('Bing')
        if cls.BRAVE_API_KEY:
            engines.append('Brave')
        if cls.GOOGLE_API_KEY and cls.GOOGLE_CSE_ID:
            engines.append('Google')
        
        return engines
    
    @classmethod
    def validate_config(cls):
        """Validate configuration and return any issues"""
        issues = []
        
        if not cls.SECRET_KEY or cls.SECRET_KEY == 'dev-secret-key-change-in-production':
            issues.append("SECRET_KEY should be changed in production")
        
        if cls.DEBUG and cls.ENABLE_HTTPS:
            issues.append("HTTPS should not be enabled in debug mode")
        
        if cls.MAX_REQUESTS_PER_WINDOW > 100:
            issues.append("MAX_REQUESTS_PER_WINDOW is very high, consider reducing")
        
        if cls.CACHE_TTL > 3600:  # 1 hour
            issues.append("CACHE_TTL is very long, consider reducing")
        
        return issues

# Create global config instance
config = Config()

# Print configuration summary
def print_config_summary():
    """Print a summary of the current configuration"""
    print("\n" + "="*60)
    print("CONFIGURATION SUMMARY")
    print("="*60)
    print(f"Debug Mode: {config.DEBUG}")
    print(f"Host: {config.HOST}:{config.PORT}")
    print(f"Available Engines: {', '.join(config.get_available_engines())}")
    print(f"Cache TTL: {config.CACHE_TTL}s")
    print(f"Rate Limit: {config.MAX_REQUESTS_PER_WINDOW} requests per {config.RATE_LIMIT_WINDOW}s")
    print(f"Max Results: {config.DEFAULT_MAX_RESULTS} (max: {config.MAX_MAX_RESULTS})")
    print(f"Request Timeout: {config.REQUEST_TIMEOUT}s")
    
    # Check for configuration issues
    issues = config.validate_config()
    if issues:
        print("\n[WARN] CONFIGURATION WARNINGS:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("\n[OK] Configuration looks good!")
    
    print("="*60)

if __name__ == "__main__":
    print_config_summary()

