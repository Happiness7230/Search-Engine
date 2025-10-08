from typing import List, Dict
import re

class SearchModes:
    """
    Different specialized interfaces for different use cases
    """
    
    @staticmethod
    def research_mode(results: List[Dict], query: str) -> Dict:
        """
        Research Mode: Perfect for students and academics
        - Prioritizes academic sources
        - Groups by source type
        - Extracts citations
        - Shows related papers
        """
        academic_results = []
        news_results = []
        general_results = []
        
        for result in results:
            url = result['url'].lower()
            result_type = result.get('result_type', 'general')
            
            if result_type == 'academic' or any(domain in url for domain in ['.edu', 'arxiv', 'scholar', 'researchgate', 'jstor']):
                # Extract potential citation info
                result['citation_info'] = SearchModes._extract_citation(result)
                academic_results.append(result)
            elif result_type == 'news':
                news_results.append(result)
            else:
                general_results.append(result)
        
        return {
            'mode': 'research',
            'academic_sources': academic_results,
            'news_sources': news_results,
            'general_sources': general_results,
            'total_academic': len(academic_results),
            'recommended_databases': SearchModes._suggest_databases(query)
        }
    
    @staticmethod
    def _extract_citation(result: Dict) -> Dict:
        """Extract citation information from academic results"""
        title = result.get('title', '')
        url = result['url']
        
        # Simple citation format
        return {
            'apa': f"{title}. Retrieved from {url}",
            'mla': f"\"{title}.\" Web.",
            'chicago': f"\"{title}.\" Accessed {url}."
        }
    
    @staticmethod
    def _suggest_databases(query: str) -> List[str]:
        """Suggest relevant academic databases"""
        suggestions = ['Google Scholar', 'PubMed', 'IEEE Xplore', 'JSTOR']
        
        query_lower = query.lower()
        if any(word in query_lower for word in ['medical', 'health', 'biology', 'medicine']):
            suggestions.insert(0, 'PubMed')
        elif any(word in query_lower for word in ['computer', 'engineering', 'technology']):
            suggestions.insert(0, 'IEEE Xplore')
        elif any(word in query_lower for word in ['history', 'literature', 'humanities']):
            suggestions.insert(0, 'JSTOR')
        
        return suggestions[:4]
    
    @staticmethod
    def news_mode(results: List[Dict], query: str) -> Dict:
        """
        News Mode: For current events
        - Groups by recency
        - Shows multiple perspectives
        - Identifies opinion vs fact
        - Detects bias
        """
        news_results = [r for r in results if r.get('result_type') == 'news']
        
        # Detect potential bias
        for result in news_results:
            result['source_bias'] = SearchModes._detect_bias(result)
        
        # Group by political leaning for balance
        left_leaning = [r for r in news_results if r.get('source_bias') == 'left']
        center = [r for r in news_results if r.get('source_bias') == 'center']
        right_leaning = [r for r in news_results if r.get('source_bias') == 'right']
        
        return {
            'mode': 'news',
            'all_news': news_results,
            'left_perspective': left_leaning[:3],
            'center_perspective': center[:3],
            'right_perspective': right_leaning[:3],
            'balance_score': SearchModes._calculate_balance(left_leaning, center, right_leaning)
        }
    
    @staticmethod
    def _detect_bias(result: Dict) -> str:
        """Simple bias detection (can be made more sophisticated)"""
        url = result['url'].lower()
        
        left_sources = ['nytimes', 'theguardian', 'msnbc', 'cnn', 'huffpost']
        right_sources = ['foxnews', 'breitbart', 'nypost', 'dailycaller']
        center_sources = ['reuters', 'ap', 'bbc', 'npr', 'bloomberg']
        
        for source in left_sources:
            if source in url:
                return 'left'
        for source in right_sources:
            if source in url:
                return 'right'
        for source in center_sources:
            if source in url:
                return 'center'
        
        return 'unknown'
    
    @staticmethod
    def _calculate_balance(left: List, center: List, right: List) -> str:
        """Calculate how balanced the news coverage is"""
        total = len(left) + len(center) + len(right)
        if total == 0:
            return 'No news results'
        
        if len(center) >= total * 0.5:
            return 'Well balanced'
        elif abs(len(left) - len(right)) <= 1:
            return 'Balanced perspectives'
        else:
            return 'Consider viewing multiple sources'
    
    @staticmethod
    def developer_mode(results: List[Dict], query: str) -> Dict:
        """
        Developer Mode: For programmers
        - Prioritizes Stack Overflow, GitHub, documentation
        - Shows code snippets
        - Groups by language/framework
        - Shows related repos
        """
        code_results = []
        docs_results = []
        qa_results = []
        
        for result in results:
            url = result['url'].lower()
            result_type = result.get('result_type', 'general')
            
            if result_type == 'code_repository':
                result['stars'] = SearchModes._estimate_popularity(result)
                code_results.append(result)
            elif result_type == 'qa_forum':
                qa_results.append(result)
            elif 'docs' in url or 'documentation' in url or 'api' in url:
                docs_results.append(result)
        
        # Detect programming language
        detected_language = SearchModes._detect_programming_language(query)
        
        return {
            'mode': 'developer',
            'repositories': code_results,
            'documentation': docs_results,
            'qa_forums': qa_results,
            'detected_language': detected_language,
            'related_tools': SearchModes._suggest_dev_tools(detected_language)
        }
    
    @staticmethod
    def _estimate_popularity(result: Dict) -> str:
        """Estimate repository popularity from title/snippet"""
        snippet = result.get('snippet', '').lower()
        
        if 'popular' in snippet or 'widely used' in snippet:
            return 'High'
        elif 'stars' in snippet:
            # Try to extract star count
            match = re.search(r'(\d+)k?\s*stars', snippet)
            if match:
                return f"{match.group(1)}+ stars"
        
        return 'Unknown'
    
    @staticmethod
    def _detect_programming_language(query: str) -> str:
        """Detect programming language from query"""
        query_lower = query.lower()
        
        languages = {
            'python': ['python', 'django', 'flask', 'pandas', 'numpy'],
            'javascript': ['javascript', 'js', 'react', 'vue', 'node', 'angular'],
            'java': ['java', 'spring', 'maven', 'gradle'],
            'c++': ['c++', 'cpp'],
            'ruby': ['ruby', 'rails'],
            'go': ['golang', 'go '],
            'rust': ['rust'],
            'php': ['php', 'laravel'],
        }
        
        for lang, keywords in languages.items():
            if any(keyword in query_lower for keyword in keywords):
                return lang
        
        return 'general'
    
    @staticmethod
    def _suggest_dev_tools(language: str) -> List[str]:
        """Suggest relevant development tools"""
        tools = {
            'python': ['PyCharm', 'VS Code', 'Jupyter', 'pip'],
            'javascript': ['VS Code', 'npm', 'webpack', 'ESLint'],
            'java': ['IntelliJ IDEA', 'Eclipse', 'Maven', 'Gradle'],
            'c++': ['Visual Studio', 'CLion', 'CMake', 'GCC'],
            'ruby': ['RubyMine', 'rbenv', 'bundler'],
            'go': ['GoLand', 'go mod', 'gofmt'],
            'rust': ['RustRover', 'cargo', 'rustfmt'],
            'php': ['PHPStorm', 'composer', 'XAMPP'],
        }
        
        return tools.get(language, ['VS Code', 'Git', 'Docker'])
    
    @staticmethod
    def shopping_mode(results: List[Dict], query: str) -> Dict:
        """
        Shopping Mode: For product research
        - Groups by retailer
        - Extracts prices (if available)
        - Shows reviews
        - Compares options
        """
        shopping_results = []
        review_results = []
        
        for result in results:
            url = result['url'].lower()
            snippet = result.get('snippet', '')
            
            if any(shop in url for shop in ['amazon', 'ebay', 'walmart', 'target', 'shop', 'store', 'buy']):
                # Try to extract price
                price_match = re.search(r'\$(\d+(?:,\d{3})*(?:\.\d{2})?)', snippet)
                if price_match:
                    result['extracted_price'] = price_match.group(0)
                shopping_results.append(result)
            elif any(word in snippet.lower() for word in ['review', 'rating', 'tested']):
                review_results.append(result)
        
        return {
            'mode': 'shopping',
            'product_listings': shopping_results,
            'reviews': review_results,
            'comparison_tip': 'Check multiple retailers for best price'
        }
    
    @staticmethod
    def apply_mode(results: List[Dict], query: str, mode: str) -> Dict:
        """Apply the specified search mode"""
        if mode == 'research':
            return SearchModes.research_mode(results, query)
        elif mode == 'news':
            return SearchModes.news_mode(results, query)
        elif mode == 'developer':
            return SearchModes.developer_mode(results, query)
        elif mode == 'shopping':
            return SearchModes.shopping_mode(results, query)
        else:
            # Default mode - return results as-is
            return {
                'mode': 'default',
                'results': results
            }


# Example usage
if __name__ == "__main__":
    # Test with sample results
    test_results = [
        {
            'title': 'Machine Learning Research Paper - arXiv',
            'url': 'https://arxiv.org/paper/12345',
            'snippet': 'A comprehensive study on neural networks...',
            'result_type': 'academic'
        },
        {
            'title': 'Python Tutorial - GitHub',
            'url': 'https://github.com/user/python-tutorial',
            'snippet': 'Learn Python programming with examples. 5k stars',
            'result_type': 'code_repository'
        }
    ]
    
    # Test research mode
    research_results = SearchModes.apply_mode(test_results, "machine learning research", "research")
    print("Research Mode Results:")
    print(f"Academic sources found: {research_results['total_academic']}")
    print(f"Recommended databases: {', '.join(research_results['recommended_databases'])}")
    
    # Test developer mode
    dev_results = SearchModes.apply_mode(test_results, "python tutorial", "developer")
    print("\nDeveloper Mode Results:")
    print(f"Detected language: {dev_results['detected_language']}")
    print(f"Suggested tools: {', '.join(dev_results['related_tools'])}")