import requests
from duckduckgo_search import DDGS
from datetime import datetime
import hashlib
from typing import List, Dict
from collections import defaultdict

class MetaSearchEngine:
    def __init__(self):
        self.ddg = DDGS()
        
    def search_duckduckgo(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search using DuckDuckGo (free, no API key needed)"""
        try:
            results = []
            ddg_results = self.ddg.text(query, max_results=max_results)
            
            for idx, result in enumerate(ddg_results):
                results.append({
                    'title': result.get('title', ''),
                    'url': result.get('href', ''),
                    'snippet': result.get('body', ''),
                    'source': 'DuckDuckGo',
                    'position': idx + 1,
                    'timestamp': datetime.now().isoformat()
                })
            return results
        except Exception as e:
            print(f"DuckDuckGo error: {e}")
            return []
    
    def search_bing(self, query: str, api_key: str, max_results: int = 10) -> List[Dict]:
        """Search using Bing Web Search API (requires API key)"""
        if not api_key:
            return []
            
        try:
            endpoint = "https://api.bing.microsoft.com/v7.0/search"
            headers = {"Ocp-Apim-Subscription-Key": api_key}
            params = {"q": query, "count": max_results, "responseFilter": "Webpages"}
            
            response = requests.get(endpoint, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            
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
            print(f"Bing error: {e}")
            return []
    
    def deduplicate_results(self, all_results: List[Dict]) -> List[Dict]:
        """Remove duplicate URLs and combine information"""
        seen_urls = {}
        
        for result in all_results:
            url = result['url']
            url_hash = hashlib.md5(url.encode()).hexdigest()
            
            if url_hash not in seen_urls:
                seen_urls[url_hash] = result
                seen_urls[url_hash]['sources'] = [result['source']]
                seen_urls[url_hash]['positions'] = {result['source']: result['position']}
            else:
                # Same URL found in multiple search engines - increase its score
                if result['source'] not in seen_urls[url_hash]['sources']:
                    seen_urls[url_hash]['sources'].append(result['source'])
                    seen_urls[url_hash]['positions'][result['source']] = result['position']
        
        return list(seen_urls.values())
    
    def rank_results(self, results: List[Dict], query: str) -> List[Dict]:
        """Apply advanced ranking algorithm"""
        from smart_ranking import SmartRanking
        ranker = SmartRanking()
        return ranker.rank_results(results, query)
    
    def categorize_results(self, results: List[Dict], query: str) -> Dict[str, List[Dict]]:
        """Categorize results by type (News, Academic, Commercial, etc.)"""
        categories = defaultdict(list)
        
        for result in results:
            url = result['url'].lower()
            title = result['title'].lower()
            snippet = result['snippet'].lower()
            
            # Simple categorization rules (you can make this much more sophisticated)
            if any(domain in url for domain in ['news', 'cnn', 'bbc', 'reuters', 'nytimes']):
                categories['News'].append(result)
            elif any(domain in url for domain in ['edu', 'arxiv', 'scholar', 'researchgate']):
                categories['Academic'].append(result)
            elif any(domain in url for domain in ['github', 'stackoverflow', 'docs']):
                categories['Technical'].append(result)
            elif any(word in url for word in ['shop', 'buy', 'store', 'amazon', 'ebay']):
                categories['Shopping'].append(result)
            elif any(domain in url for domain in ['wikipedia', 'britannica']):
                categories['Reference'].append(result)
            else:
                categories['General'].append(result)
        
        return dict(categories)
    
    def search(self, query: str, bing_api_key: str = None, 
               categorize: bool = False, max_results: int = 10) -> Dict:
        """Main search function - aggregates from multiple sources"""
        print(f"Searching for: {query}")
        
        # Search multiple engines in parallel (you can add threading later)
        all_results = []
        
        # DuckDuckGo (always free)
        ddg_results = self.search_duckduckgo(query, max_results)
        all_results.extend(ddg_results)
        print(f"Got {len(ddg_results)} results from DuckDuckGo")
        
        # Bing (if API key provided)
        if bing_api_key:
            bing_results = self.search_bing(query, bing_api_key, max_results)
            all_results.extend(bing_results)
            print(f"Got {len(bing_results)} results from Bing")
        
        # Deduplicate
        unique_results = self.deduplicate_results(all_results)
        print(f"After deduplication: {len(unique_results)} unique results")
        
        # Apply custom ranking
        ranked_results = self.rank_results(unique_results, query)
        
        # Categorize if requested
        if categorize:
            categorized = self.categorize_results(ranked_results, query)
            return {
                'query': query,
                'total_results': len(ranked_results),
                'categories': categorized,
                'all_results': ranked_results,
                'timestamp': datetime.now().isoformat()
            }
        
        return {
            'query': query,
            'total_results': len(ranked_results),
            'results': ranked_results,
            'timestamp': datetime.now().isoformat()
        }


# Example usage
if __name__ == "__main__":
    engine = MetaSearchEngine()
    
    # Simple search
    results = engine.search("Python programming tutorials", categorize=True)
    
    print(f"\n=== Search Results for: {results['query']} ===")
    print(f"Total unique results: {results['total_results']}\n")
    
    # Show categorized results
    if 'categories' in results:
        for category, items in results['categories'].items():
            print(f"\n--- {category} ({len(items)} results) ---")
            for idx, item in enumerate(items[:3], 1):  # Show top 3 per category
                print(f"{idx}. {item['title']}")
                print(f"   URL: {item['url']}")
                print(f"   Sources: {', '.join(item['sources'])}")
                print(f"   Score: {item.get('ranking_score', item.get('custom_score', 0)):.2f}")
                print(f"   Type: {item.get('result_type', 'unknown')}")
                print()