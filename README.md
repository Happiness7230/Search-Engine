# 🔍 PrivSearch - Privacy-Focused Meta Search Engine

A high-performance, privacy-focused meta search engine that aggregates results from multiple search engines with intelligent ranking and specialized search modes.

## ✨ Features

### 🚀 **Performance & Scalability**
- **Async Processing**: Parallel search requests for faster results
- **Intelligent Caching**: In-memory caching with TTL for improved performance
- **Connection Pooling**: Optimized HTTP requests with connection reuse
- **Performance Monitoring**: Real-time performance metrics and statistics

### 🔒 **Privacy & Security**
- **No Query Logging**: Queries are not stored or logged
- **Rate Limiting**: Configurable rate limiting to prevent abuse
- **URL Cleaning**: Automatic removal of tracking parameters
- **Privacy Headers**: Comprehensive privacy-focused HTTP headers
- **GDPR Compliant**: Built with privacy regulations in mind

### 🧠 **Intelligent Ranking**
- **Cross-Engine Consensus**: Results appearing in multiple engines get higher scores
- **Domain Authority**: Trusted sources (Wikipedia, GitHub, academic sites) prioritized
- **Content Quality**: Filters out clickbait and low-quality content
- **Query Intent Matching**: Boosts relevant result types based on search intent
- **Diversity Scoring**: Prevents over-representation from single domains

### 🎯 **Specialized Search Modes**
- **Research Mode**: Academic sources with citation formatting
- **News Mode**: Multiple political perspectives with bias detection
- **Developer Mode**: Code repositories and technical documentation
- **Shopping Mode**: Price extraction and retailer comparison

### 🔧 **Advanced Features**
- **Multiple Search Engines**: DuckDuckGo, Bing, Brave (with API keys)
- **Result Categorization**: Automatic categorization by content type
- **Search Filters**: Date range, domain, file type filtering
- **Performance Analytics**: Detailed performance metrics
- **Cache Management**: Real-time cache statistics and management

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip
- (Optional) API keys for Bing, Brave, or Google search

### Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Search-Engine-wedapp
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (optional)
   ```bash
   # Create .env file
   echo "BING_API_KEY=your_bing_api_key" >> .env
   echo "BRAVE_API_KEY=your_brave_api_key" >> .env
   echo "FLASK_DEBUG=True" >> .env
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - **Basic Search**: `http://localhost:5000/`
   - **Advanced Search**: `http://localhost:5000/advanced`
   - **Health Check**: `http://localhost:5000/health`
   - **Analytics**: `http://localhost:5000/analytics`

### Production Deployment

1. **Run deployment script**
   ```bash
   python deploy.py
   ```

2. **Start production server**
   ```bash
   python start_production.py start
   ```

3. **Monitor the application**
   ```bash
   python start_production.py status
   python start_production.py health
   python start_production.py logs
   ```

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

1. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Application: `http://localhost:5000`
   - With Nginx: `http://localhost:80`

### Using Docker directly

```bash
# Build the image
docker build -t privsearch .

# Run the container
docker run -p 5000:5000 \
  -e BING_API_KEY=your_api_key \
  -e BRAVE_API_KEY=your_api_key \
  privsearch
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_DEBUG` | `True` | Enable debug mode |
| `BING_API_KEY` | - | Bing Web Search API key |
| `BRAVE_API_KEY` | - | Brave Search API key |
| `CACHE_TTL` | `600` | Cache time-to-live in seconds |
| `RATE_LIMIT_WINDOW` | `60` | Rate limit window in seconds |
| `MAX_REQUESTS_PER_WINDOW` | `10` | Max requests per window |
| `LOG_LEVEL` | `INFO` | Logging level |
| `ENABLE_FILE_LOGGING` | `False` | Enable file logging |

### API Keys Setup

1. **Bing Web Search API**
   - Go to [Azure Cognitive Services](https://azure.microsoft.com/en-us/services/cognitive-services/bing-web-search-api/)
   - Create a new resource
   - Copy the API key to `BING_API_KEY`

2. **Brave Search API**
   - Visit [Brave Search API](https://brave.com/search/api/)
   - Sign up for an API key
   - Copy the key to `BRAVE_API_KEY`

## 📊 API Endpoints

### Search
```http
POST /search
Content-Type: application/json

{
  "query": "python programming tutorial",
  "categorize": true,
  "max_results": 20
}
```

### Statistics
```http
GET /stats
```

### Cache Management
```http
POST /cache/clear
POST /cache/cleanup
```

### Health Check
```http
GET /test
GET /health
```

### Monitoring & Analytics
```http
GET /analytics
GET /analytics/performance
GET /analytics/behavior
GET /analytics/trending
GET /monitoring/metrics
GET /monitoring/summary
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Browser   │────│   Flask App      │────│  Search Engines │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                       ┌──────┴──────┐
                       │             │
                  ┌────▼────┐   ┌────▼────┐
                  │  Cache  │   │ Logger  │
                  │ Manager │   │ System  │
                  └─────────┘   └─────────┘
```

### Components

- **Flask App**: Main web application and API
- **Async Search Engine**: High-performance search aggregation
- **Cache Manager**: Intelligent caching system
- **Smart Ranking**: Advanced result ranking algorithm
- **Privacy Layer**: Privacy and security features
- **Logger**: Comprehensive logging system

## 🔧 Development

### Running in Development Mode

```bash
# Enable debug mode
export FLASK_DEBUG=True

# Run with auto-reload
python app.py
```

### Testing

```bash
# Test basic functionality
python test_advanced_features.py

# Test production features
python test_production_features.py

# Manual API testing
curl -X POST http://localhost:5000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "python tutorial", "categorize": true}'

# Check health
curl http://localhost:5000/health

# Get analytics
curl http://localhost:5000/analytics
```

### Performance Monitoring

- Visit `/stats` for real-time performance metrics
- Check cache hit rates and search times
- Monitor rate limiting and error rates

## 🚀 Production Deployment

### Using Gunicorn

```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 30 app:app
```

### Using Docker with Nginx

```bash
docker-compose up -d
```

### Environment Setup

```bash
# Production environment variables
export FLASK_ENV=production
export FLASK_DEBUG=False
export SECRET_KEY=your-secret-key
export BING_API_KEY=your-bing-key
export BRAVE_API_KEY=your-brave-key
```

## 📈 Performance Optimization

### Caching
- Results are cached for 10 minutes by default
- Cache hit rates typically 60-80% for repeated queries
- Automatic cache cleanup of expired entries

### Async Processing
- Parallel requests to multiple search engines
- Typical search time: 1-3 seconds
- Supports up to 5 concurrent search engines

### Rate Limiting
- 10 requests per minute per IP by default
- Configurable rate limiting windows
- Automatic cleanup of rate limit data

## 🔒 Privacy & Security

### Data Protection
- No query logging or storage
- Automatic URL cleaning (removes tracking parameters)
- Privacy-focused HTTP headers
- GDPR compliant design

### Security Features
- Rate limiting to prevent abuse
- Input sanitization and validation
- Secure headers (HSTS, CSP, etc.)
- Optional HTTPS support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Issues**: Report bugs and feature requests on GitHub
- **Documentation**: Check the inline code documentation
- **Performance**: Monitor via `/stats` endpoint

## 🔮 Roadmap

- [ ] Additional search engines (Google, Yandex)
- [ ] Image search capabilities
- [ ] Advanced query syntax support
- [ ] User preferences and personalization
- [ ] Mobile app (PWA)
- [ ] Machine learning-based ranking improvements
- [ ] Real-time trending topics
- [ ] API authentication system

---

**PrivSearch** - Search smarter, search privately. 🔍✨

