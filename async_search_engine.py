import asyncio
import aiohttp
import time
from typing import List, Dict, Optional, Any
from datetime import datetime
from duckduckgo_search import DDGS
from cache_manager import search_cache

class AsyncSearchEngine:
    """
    High-performance async search engine with caching and parallel requests
    """
    
    def __init__(self):
        self.ddg = DDGS()
        self.session = None
        self.timeout = aiohttp.ClientTimeout(total=10)
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def search_duckduckgo_async(self, query: str, max_results: int = 10) -> List[Dict]:
        """Async DuckDuckGo search"""
        try:
            # Run DDGS in thread pool since it's not async
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None, 
                lambda: list(self.ddg.text(query, max_results=max_results))
            )
            
            formatted_results = []
            for idx, result in enumerate(results):
                formatted_results.append({
                    'title': result.get('title', ''),
                    'url': result.get('href', ''),
                    'snippet': result.get('body', ''),
                    'source': 'DuckDuckGo',
                    'position': idx + 1,
                    'timestamp': datetime.now().isoformat()
                })
            
            return formatted_results
        except Exception as e:
            print(f"DuckDuckGo async error: {e}")
            return []
    
    async def search_bing_async(self, query: str, api_key: str, max_results: int = 10) -> List[Dict]:
        """Async Bing search"""
        if not api_key or not self.session:
            return []
        
        try:
            endpoint = "https://api.bing.microsoft.com/v7.0/search"
            headers = {"Ocp-Apim-Subscription-Key": api_key}
            params = {"q": query, "count": max_results, "responseFilter": "Webpages"}
            
            async with self.session.get(endpoint, headers=headers, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                
                results = []
                for idx, item in enumerate(data.get('webPages', {}).get('value', [])):
                    results.append({
                        'title': item.get('name', ''),
                        'url': item.get('url', ''),
                        'snippet': item.get('snippet', ''),
                        'source': 'Bing',
                        'position': idx + 1,
                        'timestamp': datetime.now().isoformat()
                    })
                
                return results
        except Exception as e:
            print(f"Bing async error: {e}")
            return []
    
    async def search_brave_async(self, query: str, api_key: str, max_results: int = 10) -> List[Dict]:
        """Async Brave search (if API key available)"""
        if not api_key or not self.session:
            return []
        
        try:
            endpoint = "https://api.search.brave.com/res/v1/web/search"
            headers = {
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "X-Subscription-Token": api_key
            }
            params = {"q": query, "count": max_results}
            
            async with self.session.get(endpoint, headers=headers, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                
                results = []
                for idx, item in enumerate(data.get('web', {}).get('results', [])):
                    results.append({
                        'title': item.get('title', ''),
                        'url': item.get('url', ''),
                        'snippet': item.get('description', ''),
                        'source': 'Brave',
                        'position': idx + 1,
                        'timestamp': datetime.now().isoformat()
                    })
                
                return results
        except Exception as e:
            print(f"Brave async error: {e}")
            return []
    
    async def search_all_engines(self, query: str, bing_api_key: str = None, 
                                brave_api_key: str = None, max_results: int = 10) -> List[Dict]:
        """Search all available engines in parallel"""
        
        # Check cache first
        cached_result = search_cache.get(query, max_results=max_results)
        if cached_result:
            print(f"Cache hit for query: {query}")
            return cached_result.get('results', [])
        
        print(f"Cache miss for query: {query}, searching engines...")
        
        # Create tasks for parallel execution
        tasks = []
        
        # Always include DuckDuckGo (free)
        tasks.append(self.search_duckduckgo_async(query, max_results))
        
        # Add Bing if API key available
        if bing_api_key:
            tasks.append(self.search_bing_async(query, bing_api_key, max_results))
        
        # Add Brave if API key available
        if brave_api_key:
            tasks.append(self.search_brave_async(query, brave_api_key, max_results))
        
        # Execute all searches in parallel
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        search_time = time.time() - start_time
        
        # Flatten results and filter out exceptions
        all_results = []
        for result in results:
            if isinstance(result, list):
                all_results.extend(result)
            elif isinstance(result, Exception):
                print(f"Search engine error: {result}")
        
        print(f"Parallel search completed in {search_time:.2f}s, got {len(all_results)} results")
        
        # Cache the results
        search_cache.set(query, {'results': all_results}, ttl=600, max_results=max_results)
        
        return all_results
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        return {
            'cache_stats': search_cache.get_stats(),
            'cache_info': search_cache.get_cache_info()
        }


# Example usage
async def main():
    async with AsyncSearchEngine() as engine:
        results = await engine.search_all_engines("Python programming tutorial")
        print(f"Found {len(results)} results")
        
        # Show performance stats
        stats = engine.get_performance_stats()
        print(f"Cache hit rate: {stats['cache_stats']['hit_rate_percent']}%")

if __name__ == "__main__":
    asyncio.run(main())

