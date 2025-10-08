from flask import Flask, render_template_string, request, jsonify, make_response
import os
import traceback
import sys
import asyncio
import time
from datetime import datetime

# Add better error handling for imports
try:
    from meta_search_backend import MetaSearchEngine
    print("[OK] meta_search_backend imported successfully")
except Exception as e:
    print(f"[ERROR] importing meta_search_backend: {e}")
    print(f"   Make sure meta_search_backend.py is in the same folder")
    sys.exit(1)

try:
    from async_search_engine import AsyncSearchEngine
    print("[OK] async_search_engine imported successfully")
except Exception as e:
    print(f"[ERROR] importing async_search_engine: {e}")
    print(f"   Make sure async_search_engine.py is in the same folder")
    sys.exit(1)

try:
    from privacy_utils import PrivacyLayer, PrivacyAudit
    print("[OK] privacy_utils imported successfully")
except Exception as e:
    print(f"[ERROR] importing privacy_utils: {e}")
    print(f"   Make sure privacy_utils.py is in the same folder")
    sys.exit(1)

try:
    from cache_manager import search_cache
    print("[OK] cache_manager imported successfully")
except Exception as e:
    print(f"[ERROR] importing cache_manager: {e}")
    print(f"   Make sure cache_manager.py is in the same folder")
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv()
    print("[OK] dotenv loaded")
except:
    print("[WARN] dotenv not found (optional)")

try:
    from config import config, print_config_summary
    print("[OK] config imported successfully")
except Exception as e:
    print(f"[ERROR] importing config: {e}")
    sys.exit(1)

try:
    from logger import search_logger, log_search_request, log_search_response, log_error
    print("[OK] logger imported successfully")
except Exception as e:
    print(f"[ERROR] importing logger: {e}")
    sys.exit(1)

try:
    from query_parser import AdvancedQueryParser
    print("[OK] query_parser imported successfully")
except Exception as e:
    print(f"[ERROR] importing query_parser: {e}")
    sys.exit(1)

try:
    from search_suggestions import search_suggestions
    print("[OK] search_suggestions imported successfully")
except Exception as e:
    print(f"[ERROR] importing search_suggestions: {e}")
    sys.exit(1)

try:
    from result_filters import ResultFilters
    print("[OK] result_filters imported successfully")
except Exception as e:
    print(f"[ERROR] importing result_filters: {e}")
    sys.exit(1)

try:
    from health_monitor import health_monitor
    print("[OK] health_monitor imported successfully")
except Exception as e:
    print(f"[ERROR] importing health_monitor: {e}")
    sys.exit(1)

try:
    from analytics_dashboard import analytics_dashboard
    print("[OK] analytics_dashboard imported successfully")
except Exception as e:
    print(f"[ERROR] importing analytics_dashboard: {e}")
    sys.exit(1)

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['DEBUG'] = config.DEBUG

search_engine = MetaSearchEngine()
privacy_layer = PrivacyLayer()
query_parser = AdvancedQueryParser()
result_filters = ResultFilters()

# Performance tracking
performance_stats = {
    'total_searches': 0,
    'total_search_time': 0,
    'cache_hits': 0,
    'cache_misses': 0,
    'start_time': time.time()
}

# Enable debug mode
app.config['DEBUG'] = True
app.config['PROPAGATE_EXCEPTIONS'] = True

# HTML Template (simplified for debugging)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PrivSearch - Debug Mode</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            text-align: center;
            color: white;
            padding: 40px 0;
        }
        .header h1 { font-size: 3em; margin-bottom: 10px; }
        .debug-notice {
            background: #ff6b6b;
            color: white;
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        .search-box {
            background: white;
            border-radius: 50px;
            padding: 10px 20px;
            display: flex;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            margin-bottom: 30px;
        }
        .search-box input {
            flex: 1;
            border: none;
            outline: none;
            font-size: 1.1em;
            padding: 10px;
        }
        .search-box button {
            background: #667eea;
            color: white;
            border: none;
            border-radius: 25px;
            padding: 10px 30px;
            font-size: 1em;
            cursor: pointer;
        }
        .search-box button:hover { background: #764ba2; }
        .results-container, .error-container {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            display: none;
        }
        .error-container {
            background: #fff5f5;
            border: 2px solid #ff6b6b;
        }
        .error-container h3 { color: #ff6b6b; margin-bottom: 15px; }
        .error-details {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            font-family: monospace;
            font-size: 0.9em;
            white-space: pre-wrap;
            overflow-x: auto;
        }
        .loading {
            text-align: center;
            padding: 40px;
            display: none;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .result-item {
            padding: 15px;
            margin-bottom: 15px;
            border-left: 3px solid #667eea;
            background: #f9f9f9;
            border-radius: 5px;
        }
        .result-title {
            font-size: 1.2em;
            color: #2c3e50;
            text-decoration: none;
            display: block;
            margin-bottom: 5px;
        }
        .result-title:hover { color: #667eea; }
        .result-url {
            color: #27ae60;
            font-size: 0.9em;
            margin-bottom: 8px;
            word-break: break-all;
        }
        .result-snippet {
            color: #555;
            line-height: 1.6;
            margin-bottom: 8px;
        }
        .badge {
            background: #667eea;
            color: white;
            padding: 3px 8px;
            border-radius: 10px;
            font-size: 0.8em;
            margin-right: 5px;
        }
        .performance-info {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            padding: 15px;
            margin: 20px 0;
            font-size: 0.9em;
        }
        .performance-info h4 {
            margin: 0 0 10px 0;
            color: #495057;
        }
        .performance-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
        }
        .stat-item {
            text-align: center;
            padding: 8px;
            background: white;
            border-radius: 5px;
            border: 1px solid #dee2e6;
        }
        .stat-value {
            font-weight: bold;
            color: #667eea;
            font-size: 1.1em;
        }
        .stat-label {
            font-size: 0.8em;
            color: #6c757d;
            margin-top: 2px;
        }
        .search-filters {
            background: white;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .filter-group {
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }
        .filter-item {
            display: flex;
            align-items: center;
            gap: 5px;
        }
        .filter-item label {
            font-size: 0.9em;
            color: #495057;
        }
        .filter-item select, .filter-item input {
            padding: 5px 10px;
            border: 1px solid #ced4da;
            border-radius: 5px;
            font-size: 0.9em;
        }
        .result-meta {
            display: flex;
            gap: 15px;
            align-items: center;
            margin-top: 8px;
            font-size: 0.8em;
            color: #6c757d;
        }
        .result-meta span {
            display: flex;
            align-items: center;
            gap: 3px;
        }
        .result-meta .score {
            background: #28a745;
            color: white;
            padding: 2px 6px;
            border-radius: 10px;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>PrivSearch</h1>
            <p>Debug Mode - Error Detection Enabled</p>
        </div>
        
        <div class="debug-notice">
            Debug Mode Active - Check browser console (F12) and terminal for detailed errors
        </div>
        
        <div class="search-box">
            <input type="text" id="searchInput" placeholder="Search to test..." />
            <button onclick="performSearch()">Search</button>
        </div>
        
        <div class="search-filters">
            <div class="filter-group">
                <div class="filter-item">
                    <label for="maxResults">Max Results:</label>
                    <select id="maxResults">
                        <option value="10">10</option>
                        <option value="20">20</option>
                        <option value="50">50</option>
                    </select>
                </div>
                <div class="filter-item">
                    <label for="categorize">
                        <input type="checkbox" id="categorize" checked>
                        Categorize Results
                    </label>
                </div>
                <div class="filter-item">
                    <button onclick="clearCache()" style="background: #dc3545; color: white; border: none; padding: 5px 15px; border-radius: 5px; cursor: pointer;">
                        Clear Cache
                    </button>
                </div>
            </div>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p style="margin-top: 20px; color: white;">Searching...</p>
        </div>
        
        <div class="error-container" id="errorContainer">
            <h3>Error Detected</h3>
            <div id="errorMessage"></div>
            <div class="error-details" id="errorDetails"></div>
        </div>
        
        <div class="results-container" id="results"></div>
    </div>
    
    <script>
        console.log("Page loaded successfully");
        
        document.getElementById('searchInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') performSearch();
        });
        
        async function performSearch() {
            const query = document.getElementById('searchInput').value.trim();
            if (!query) {
                alert('Please enter a search query');
                return;
            }
            
            const maxResults = parseInt(document.getElementById('maxResults').value);
            const categorize = document.getElementById('categorize').checked;
            
            console.log('Searching for:', query, 'Max results:', maxResults, 'Categorize:', categorize);
            
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            document.getElementById('errorContainer').style.display = 'none';
            
            try {
                console.log('Sending request to /search');
                
                const response = await fetch('/search', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        query, 
                        categorize: categorize,
                        max_results: maxResults
                    })
                });
                
                console.log('Response status:', response.status);
                
                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(`HTTP ${response.status}: ${errorText}`);
                }
                
                const data = await response.json();
                console.log('Response data:', data);
                
                if (data.error) {
                    showError('Server Error', data.error, data.details || '');
                    return;
                }
                
                displayResults(data);
                
            } catch (error) {
                console.error('Search error:', error);
                showError('Request Failed', error.message, error.stack || '');
            } finally {
                document.getElementById('loading').style.display = 'none';
            }
        }
        
        async function clearCache() {
            try {
                const response = await fetch('/cache/clear', { method: 'POST' });
                const data = await response.json();
                
                if (data.status === 'success') {
                    alert('Cache cleared successfully!');
                } else {
                    alert('Error clearing cache: ' + data.message);
                }
            } catch (error) {
                console.error('Cache clear error:', error);
                alert('Error clearing cache: ' + error.message);
            }
        }
        
        async function loadStats() {
            try {
                const response = await fetch('/stats');
                const data = await response.json();
                console.log('Performance stats:', data);
                return data;
            } catch (error) {
                console.error('Stats error:', error);
                return null;
            }
        }
        
        function showError(title, message, details) {
            const errorContainer = document.getElementById('errorContainer');
            document.getElementById('errorMessage').innerHTML = `<strong>${title}:</strong> ${message}`;
            document.getElementById('errorDetails').textContent = details;
            errorContainer.style.display = 'block';
        }
        
        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            
            if (!data.total_results || data.total_results === 0) {
                resultsDiv.innerHTML = '<p>No results found. Try a different query.</p>';
                resultsDiv.style.display = 'block';
                return;
            }
            
            let html = `<h2>Found ${data.total_results} results</h2>`;
            
            // Add performance information
            if (data.performance) {
                const perf = data.performance;
                html += `
                    <div class="performance-info">
                        <h4>Search Performance</h4>
                        <div class="performance-stats">
                            <div class="stat-item">
                                <div class="stat-value">${perf.search_time_seconds}s</div>
                                <div class="stat-label">Search Time</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value">${perf.engines_used ? perf.engines_used.join(', ') : 'Unknown'}</div>
                                <div class="stat-label">Engines Used</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value">${perf.cache_stats ? perf.cache_stats.hit_rate_percent + '%' : 'N/A'}</div>
                                <div class="stat-label">Cache Hit Rate</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value">${perf.cache_stats ? perf.cache_stats.cache_size : 'N/A'}</div>
                                <div class="stat-label">Cache Entries</div>
                            </div>
                        </div>
                    </div>
                `;
            }
            
            // Display categorized results if available
            if (data.categories) {
                Object.entries(data.categories).forEach(([category, items]) => {
                    if (items.length > 0) {
                        html += `<h3>${category} (${items.length} results)</h3>`;
                        items.forEach((item, idx) => {
                            html += formatResultItem(item, idx + 1);
                        });
                    }
                });
            } else {
                // Display all results
                const allResults = data.all_results || data.results || [];
                allResults.forEach((item, idx) => {
                    html += formatResultItem(item, idx + 1);
                });
            }
            
            resultsDiv.innerHTML = html;
            resultsDiv.style.display = 'block';
        }
        
        function formatResultItem(item, idx) {
            const sources = (item.sources || []).map(s => `<span class="badge">${s}</span>`).join(' ');
            const score = (item.ranking_score || item.custom_score || 0).toFixed(2);
            const resultType = item.result_type || 'general';
            const urlCleaned = item.url_cleaned ? '[CLEANED]' : '';
            
            return `
                <div class="result-item">
                    <a href="${item.url}" target="_blank" class="result-title">
                        ${idx}. ${item.title || 'No title'}
                    </a>
                    <div class="result-url">${urlCleaned} ${item.url}</div>
                    <div class="result-snippet">${item.snippet || 'No snippet'}</div>
                    <div class="result-meta">
                        <span>Sources: ${sources || 'Unknown'}</span>
                        <span class="score">Score: ${score}</span>
                        <span>Type: ${resultType}</span>
                        ${item.diversity_penalty ? `<span>Diversity: ${item.diversity_penalty.toFixed(1)}</span>` : ''}
                    </div>
                </div>
            `;
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    print("Home page requested")
    response = make_response(render_template_string(HTML_TEMPLATE))
    return response

@app.route('/advanced')
def advanced_search():
    """Advanced search interface"""
    try:
        with open('templates/advanced_search.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        return html_content
    except FileNotFoundError:
        return "Advanced search interface not found", 404

async def perform_async_search(query: str, bing_api_key: str = None, brave_api_key: str = None, 
                              categorize: bool = False, max_results: int = 10):
    """Perform async search with caching and parallel processing"""
    async with AsyncSearchEngine() as async_engine:
        # Get raw results from all engines
        all_results = await async_engine.search_all_engines(
            query, bing_api_key, brave_api_key, max_results
        )
        
        # Import here to avoid circular imports
        from meta_search_backend import MetaSearchEngine
        from smart_ranking import SmartRanking
        
        # Use existing deduplication and ranking logic
        temp_engine = MetaSearchEngine()
        unique_results = temp_engine.deduplicate_results(all_results)
        ranked_results = temp_engine.rank_results(unique_results, query)
        
        # Categorize if requested
        if categorize:
            categorized = temp_engine.categorize_results(ranked_results, query)
            return {
                'query': query,
                'total_results': len(ranked_results),
                'categories': categorized,
                'all_results': ranked_results,
                'timestamp': datetime.now().isoformat(),
                'search_engines_used': list(set(r.get('source', 'Unknown') for r in all_results))
            }
        
        return {
            'query': query,
            'total_results': len(ranked_results),
            'results': ranked_results,
            'timestamp': datetime.now().isoformat(),
            'search_engines_used': list(set(r.get('source', 'Unknown') for r in all_results))
        }

@app.route('/search', methods=['POST'])
def search():
    print("\n" + "="*60)
    print("SEARCH REQUEST RECEIVED")
    print("="*60)
    
    start_time = time.time()
    
    try:
        # Get request data
        data = request.json
        query = data.get('query', '')
        categorize = data.get('categorize', False)
        max_results = data.get('max_results', 10)
        filters = data.get('filters', {})
        intent = data.get('intent', 'auto')
        
        print(f"Query: {query}")
        print(f"Categorize: {categorize}")
        print(f"Max results: {max_results}")
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        # Check rate limit
        client_ip = privacy_layer.get_safe_client_ip(request)
        print(f"Client IP: {client_ip}")
        
        allowed, error_message = privacy_layer.check_rate_limit(client_ip)
        if not allowed:
            print(f"Rate limit exceeded for {client_ip}")
            return jsonify({'error': error_message}), 429
        
        # Anonymize query
        privacy_layer.anonymize_query(query)
        
        # Get API keys from config
        bing_api_key = config.BING_API_KEY
        brave_api_key = config.BRAVE_API_KEY
        
        if bing_api_key:
            print("[OK] Bing API key found")
        if brave_api_key:
            print("[OK] Brave API key found")
        if not bing_api_key and not brave_api_key:
            print("[INFO] No API keys found (will use DuckDuckGo only)")
        
        # Parse advanced query if needed
        parsed_query = query_parser.parse_query(query)
        if intent != 'auto' and intent != parsed_query['intent']:
            # Override detected intent if specified
            parsed_query['intent'] = intent
        
        # Log search request (privacy-safe)
        query_hash = hash(query) % 1000000
        log_search_request(query, client_ip, max_results=max_results, categorize=categorize)
        
        # Perform async search
        print("Starting async search...")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            results = loop.run_until_complete(
                perform_async_search(query, bing_api_key, brave_api_key, categorize, max_results)
            )
        finally:
            loop.close()
        
        search_time = time.time() - start_time
        print(f"Search completed in {search_time:.2f}s: {results.get('total_results', 0)} results")
        
        # Log search response
        engines_used = results.get('search_engines_used', [])
        cache_hit = results.get('performance', {}).get('cache_stats', {}).get('hits', 0) > 0
        log_search_response(query_hash, results.get('total_results', 0), search_time, engines_used, cache_hit=cache_hit)
        
        # Record analytics
        intent = parsed_query['intent']
        results_count = results.get('total_results', 0)
        analytics_dashboard.record_search(
            query=query,
            intent=intent,
            results_count=results_count,
            search_time=search_time,
            engines_used=engines_used,
            cache_hit=cache_hit,
            user_ip=client_ip,
            filters=filters
        )
        
        # Update performance stats
        performance_stats['total_searches'] += 1
        performance_stats['total_search_time'] += search_time
        
        # Apply result filters if specified
        if filters:
            print(f"Applying filters: {filters}")
            if 'categories' in results:
                for category, items in results['categories'].items():
                    filtered_items = result_filters.apply_filters(items, filters)
                    results['categories'][category] = filtered_items
            elif 'results' in results:
                filtered_results = result_filters.apply_filters(results['results'], filters)
                results['results'] = filtered_results
            elif 'all_results' in results:
                filtered_results = result_filters.apply_filters(results['all_results'], filters)
                results['all_results'] = filtered_results
        
        # Clean URLs
        if 'categories' in results:
            for category, items in results['categories'].items():
                for item in items:
                    original_url = item['url']
                    item['url'] = privacy_layer.strip_tracking_params(original_url)
                    item['url_cleaned'] = (original_url != item['url'])
        elif 'results' in results:
            for item in results['results']:
                original_url = item['url']
                item['url'] = privacy_layer.strip_tracking_params(original_url)
                item['url_cleaned'] = (original_url != item['url'])
        elif 'all_results' in results:
            for item in results['all_results']:
                original_url = item['url']
                item['url'] = privacy_layer.strip_tracking_params(original_url)
                item['url_cleaned'] = (original_url != item['url'])
        
        # Add performance info and query analysis
        results['performance'] = {
            'search_time_seconds': round(search_time, 2),
            'engines_used': results.get('search_engines_used', []),
            'cache_stats': search_cache.get_stats()
        }
        
        # Add query analysis
        results['query_analysis'] = {
            'intent': parsed_query['intent'],
            'confidence': parsed_query['confidence'],
            'suggestions': parsed_query['suggestions'][:5],
            'operators': parsed_query['operators']
        }
        
        print("Sending results back to client")
        return jsonify(results)
        
    except Exception as e:
        error_trace = traceback.format_exc()
        search_time = time.time() - start_time
        print("="*60)
        print("ERROR OCCURRED:")
        print(error_trace)
        print("="*60)
        
        # Log error
        log_error(type(e).__name__, str(e), client_ip=client_ip, query_hash=query_hash if 'query_hash' in locals() else None)
        
        # Record analytics error
        analytics_dashboard.record_error(type(e).__name__, str(e), client_ip)
        
        return jsonify({
            'error': str(e),
            'details': error_trace,
            'type': type(e).__name__,
            'search_time_seconds': round(search_time, 2)
        }), 500

@app.route('/test')
def test():
    """Test endpoint to verify server is running"""
    return jsonify({
        'status': 'ok',
        'message': 'Server is running!',
        'imports': {
            'meta_search_backend': 'ok',
            'async_search_engine': 'ok',
            'privacy_layer': 'ok',
            'cache_manager': 'ok'
        },
        'uptime_seconds': round(time.time() - performance_stats['start_time'], 2)
    })

@app.route('/stats')
def stats():
    """Get performance and cache statistics"""
    avg_search_time = 0
    if performance_stats['total_searches'] > 0:
        avg_search_time = performance_stats['total_search_time'] / performance_stats['total_searches']
    
    return jsonify({
        'performance': {
            'total_searches': performance_stats['total_searches'],
            'average_search_time_seconds': round(avg_search_time, 2),
            'total_search_time_seconds': round(performance_stats['total_search_time'], 2),
            'uptime_seconds': round(time.time() - performance_stats['start_time'], 2)
        },
        'cache': search_cache.get_stats(),
        'cache_details': search_cache.get_cache_info()
    })

@app.route('/cache/clear', methods=['POST'])
def clear_cache():
    """Clear the search cache"""
    try:
        search_cache.clear()
        return jsonify({
            'status': 'success',
            'message': 'Cache cleared successfully',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/cache/cleanup', methods=['POST'])
def cleanup_cache():
    """Clean up expired cache entries"""
    try:
        cleaned_count = search_cache.cleanup_expired()
        return jsonify({
            'status': 'success',
            'message': f'Cleaned up {cleaned_count} expired entries',
            'timestamp': datetime.now().isoformat(),
            'cache_stats': search_cache.get_stats()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/suggestions', methods=['POST'])
def get_suggestions():
    """Get search suggestions for autocomplete"""
    try:
        data = request.json
        query = data.get('query', '').strip()
        
        if len(query) < 2:
            return jsonify({'suggestions': []})
        
        # Get autocomplete suggestions
        suggestions = search_suggestions.get_autocomplete_suggestions(query, 8)
        
        # Record the search for analytics
        client_ip = privacy_layer.get_safe_client_ip(request)
        search_suggestions.record_search(query, client_ip)
        
        return jsonify({'suggestions': suggestions})
        
    except Exception as e:
        log_error('SuggestionsError', str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/examples')
def get_examples():
    """Get search examples"""
    try:
        examples = query_parser.get_query_examples()
        return jsonify({'examples': examples})
        
    except Exception as e:
        log_error('ExamplesError', str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/related', methods=['POST'])
def get_related_searches():
    """Get related search suggestions"""
    try:
        data = request.json
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'related': []})
        
        related = search_suggestions.get_related_searches(query, 6)
        return jsonify({'related': related})
        
    except Exception as e:
        log_error('RelatedError', str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/trending')
def get_trending():
    """Get trending search topics"""
    try:
        trending = search_suggestions.get_trending_searches(10)
        return jsonify({'trending': trending})
        
    except Exception as e:
        log_error('TrendingError', str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/parse-query', methods=['POST'])
def parse_query():
    """Parse advanced search query"""
    try:
        data = request.json
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        parsed = query_parser.parse_query(query)
        return jsonify(parsed)
        
    except Exception as e:
        log_error('ParseError', str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Comprehensive health check endpoint"""
    try:
        health_report = health_monitor.generate_health_report()
        return jsonify(health_report)
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/analytics')
def get_analytics():
    """Get analytics dashboard data"""
    try:
        time_range = request.args.get('time_range', '24h')
        analytics_data = analytics_dashboard.get_search_analytics(time_range)
        return jsonify(analytics_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analytics/performance')
def get_performance_analytics():
    """Get performance analytics"""
    try:
        performance_data = analytics_dashboard.get_performance_metrics()
        return jsonify(performance_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analytics/behavior')
def get_behavior_analytics():
    """Get user behavior analytics"""
    try:
        behavior_data = analytics_dashboard.get_user_behavior_analytics()
        return jsonify(behavior_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analytics/trending')
def get_trending_analytics():
    """Get trending analytics"""
    try:
        trending_data = analytics_dashboard.get_trending_analytics()
        return jsonify(trending_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analytics/export')
def export_analytics():
    """Export analytics data"""
    try:
        format_type = request.args.get('format', 'json')
        export_data = analytics_dashboard.export_data(format_type)
        
        if format_type == 'json':
            import json
            return jsonify(json.loads(export_data))
        else:
            return export_data, 200, {'Content-Type': 'text/plain'}
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/monitoring/metrics')
def get_system_metrics():
    """Get system metrics"""
    try:
        metrics = health_monitor.get_system_metrics()
        return jsonify(metrics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/monitoring/summary')
def get_monitoring_summary():
    """Get monitoring summary"""
    try:
        summary = health_monitor.get_metrics_summary()
        return jsonify(summary)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("PRIVSEARCH - Privacy-Focused Meta Search Engine")
    print("="*60)
    
    # Print configuration summary
    print_config_summary()
    
    print("[OK] Flask app initialized")
    print("[OK] Search engine initialized")
    print("[OK] Privacy layer initialized")
    print("[OK] Cache manager initialized")
    print("[OK] Logger initialized")
    print("[OK] Query parser initialized")
    print("[OK] Search suggestions initialized")
    print("[OK] Result filters initialized")
    print("[OK] Health monitor initialized")
    print("[OK] Analytics dashboard initialized")
    print("="*60)
    print(f"Server starting on http://{config.HOST}:{config.PORT}")
    print("Basic search: http://localhost:5000/")
    print("Advanced search: http://localhost:5000/advanced")
    print("Test endpoint: http://localhost:5000/test")
    print("Stats endpoint: http://localhost:5000/stats")
    print("Health check: http://localhost:5000/health")
    print("Analytics: http://localhost:5000/analytics")
    print("Monitoring: http://localhost:5000/monitoring/summary")
    print("="*60)
    print("\nWaiting for requests...\n")
    
    app.run(debug=config.DEBUG, host=config.HOST, port=config.PORT)