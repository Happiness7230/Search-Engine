import json
import time
from typing import List, Dict, Optional
from collections import defaultdict, Counter
import re

class SearchSuggestions:
    """
    Intelligent search suggestions system with autocomplete and related searches
    """
    
    def __init__(self):
        # In-memory storage for suggestions (in production, use Redis or database)
        self.popular_queries = Counter()
        self.query_history = defaultdict(list)
        self.related_queries = defaultdict(set)
        self.trending_topics = []
        
        # Load initial data
        self.load_initial_suggestions()
    
    def load_initial_suggestions(self):
        """Load initial popular queries and suggestions"""
        # Popular programming and tech queries
        popular_queries = [
            'python tutorial', 'javascript tutorial', 'react tutorial',
            'machine learning', 'artificial intelligence', 'data science',
            'web development', 'mobile app development', 'cloud computing',
            'cybersecurity', 'blockchain', 'docker tutorial',
            'kubernetes', 'aws tutorial', 'git tutorial',
            'html css', 'node.js', 'vue.js', 'angular tutorial',
            'sql tutorial', 'mongodb', 'postgresql', 'redis',
            'linux commands', 'bash scripting', 'vim tutorial',
            'api development', 'rest api', 'graphql', 'microservices',
            'devops', 'ci cd', 'jenkins', 'terraform',
            'python flask', 'django tutorial', 'fastapi',
            'javascript react', 'typescript', 'webpack',
            'css flexbox', 'css grid', 'bootstrap', 'tailwind css',
            'responsive design', 'progressive web app', 'pwa',
            'mobile first', 'cross platform', 'flutter', 'react native'
        ]
        
        for query in popular_queries:
            self.popular_queries[query] = 100  # Base popularity score
        
        # Related queries mapping
        self.related_queries['python'] = {
            'python tutorial', 'python programming', 'python flask', 'python django',
            'python data science', 'python machine learning', 'python web development'
        }
        
        self.related_queries['javascript'] = {
            'javascript tutorial', 'javascript react', 'javascript node.js',
            'javascript es6', 'javascript typescript', 'javascript vue.js'
        }
        
        self.related_queries['machine learning'] = {
            'artificial intelligence', 'deep learning', 'neural networks',
            'python machine learning', 'tensorflow', 'pytorch', 'scikit-learn'
        }
        
        self.related_queries['web development'] = {
            'html css', 'javascript', 'react', 'vue.js', 'angular',
            'responsive design', 'frontend development', 'backend development'
        }
    
    def get_autocomplete_suggestions(self, partial_query: str, limit: int = 10) -> List[Dict[str, str]]:
        """
        Get autocomplete suggestions for a partial query
        """
        if not partial_query or len(partial_query) < 2:
            return []
        
        partial_lower = partial_query.lower().strip()
        suggestions = []
        
        # Find matching popular queries
        for query, popularity in self.popular_queries.most_common():
            if partial_lower in query.lower():
                suggestions.append({
                    'query': query,
                    'type': 'popular',
                    'popularity': popularity,
                    'match_type': 'contains'
                })
        
        # Find exact prefix matches
        prefix_matches = []
        for query, popularity in self.popular_queries.items():
            if query.lower().startswith(partial_lower):
                prefix_matches.append({
                    'query': query,
                    'type': 'prefix',
                    'popularity': popularity,
                    'match_type': 'prefix'
                })
        
        # Sort prefix matches first, then by popularity
        suggestions = prefix_matches + suggestions
        
        # Remove duplicates and limit results
        seen = set()
        unique_suggestions = []
        for suggestion in suggestions:
            if suggestion['query'] not in seen:
                seen.add(suggestion['query'])
                unique_suggestions.append(suggestion)
                if len(unique_suggestions) >= limit:
                    break
        
        return unique_suggestions
    
    def get_related_searches(self, query: str, limit: int = 8) -> List[str]:
        """
        Get related search suggestions based on the query
        """
        query_lower = query.lower().strip()
        related = set()
        
        # Find related queries based on keywords
        for keyword, related_set in self.related_queries.items():
            if keyword in query_lower:
                related.update(related_set)
        
        # Find queries that share common words
        query_words = set(query_lower.split())
        for other_query in self.popular_queries.keys():
            other_words = set(other_query.lower().split())
            if query_words.intersection(other_words):
                related.add(other_query)
        
        # Remove the original query and limit results
        related.discard(query_lower)
        return list(related)[:limit]
    
    def get_trending_searches(self, limit: int = 10) -> List[Dict[str, str]]:
        """
        Get trending search topics (simulated for demo)
        """
        # In a real system, this would be based on recent search volume
        trending = [
            {'query': 'chatgpt alternatives', 'trend': 'rising', 'category': 'AI'},
            {'query': 'python 3.12 features', 'trend': 'rising', 'category': 'Programming'},
            {'query': 'react 18 tutorial', 'trend': 'stable', 'category': 'Web Development'},
            {'query': 'machine learning 2024', 'trend': 'rising', 'category': 'AI'},
            {'query': 'docker best practices', 'trend': 'stable', 'category': 'DevOps'},
            {'query': 'typescript 5.0', 'trend': 'rising', 'category': 'Programming'},
            {'query': 'next.js 14', 'trend': 'rising', 'category': 'Web Development'},
            {'query': 'kubernetes security', 'trend': 'stable', 'category': 'DevOps'},
            {'query': 'web3 development', 'trend': 'falling', 'category': 'Blockchain'},
            {'query': 'rust programming', 'trend': 'rising', 'category': 'Programming'}
        ]
        
        return trending[:limit]
    
    def get_search_examples(self, category: str = None) -> List[Dict[str, str]]:
        """
        Get example searches by category
        """
        examples = {
            'programming': [
                {'query': 'python tutorial for beginners', 'description': 'Learn Python from scratch'},
                {'query': 'javascript async await', 'description': 'Understand async programming'},
                {'query': 'react hooks tutorial', 'description': 'Master React Hooks'},
                {'query': 'git merge vs rebase', 'description': 'Git workflow comparison'}
            ],
            'web_development': [
                {'query': 'responsive web design', 'description': 'Mobile-first design principles'},
                {'query': 'css grid layout', 'description': 'Modern CSS layout system'},
                {'query': 'rest api best practices', 'description': 'API design guidelines'},
                {'query': 'progressive web app', 'description': 'PWA development guide'}
            ],
            'data_science': [
                {'query': 'machine learning algorithms', 'description': 'ML algorithm overview'},
                {'query': 'python pandas tutorial', 'description': 'Data manipulation with Pandas'},
                {'query': 'data visualization python', 'description': 'Creating charts and graphs'},
                {'query': 'statistical analysis', 'description': 'Statistical methods and tests'}
            ],
            'devops': [
                {'query': 'docker containerization', 'description': 'Container deployment guide'},
                {'query': 'kubernetes orchestration', 'description': 'K8s cluster management'},
                {'query': 'ci cd pipeline', 'description': 'Continuous integration setup'},
                {'query': 'aws cloud services', 'description': 'Amazon Web Services guide'}
            ],
            'general': [
                {'query': 'how to learn programming', 'description': 'Programming learning path'},
                {'query': 'best programming languages 2024', 'description': 'Language comparison'},
                {'query': 'software development career', 'description': 'Career guidance'},
                {'query': 'coding interview preparation', 'description': 'Interview tips and tricks'}
            ]
        }
        
        if category and category in examples:
            return examples[category]
        
        # Return all examples if no category specified
        all_examples = []
        for cat_examples in examples.values():
            all_examples.extend(cat_examples)
        return all_examples
    
    def record_search(self, query: str, user_ip: str = None):
        """
        Record a search query for analytics (privacy-safe)
        """
        if not query or len(query.strip()) < 2:
            return
        
        query_clean = query.strip().lower()
        
        # Increment popularity
        self.popular_queries[query_clean] += 1
        
        # Record in user history (if IP provided)
        if user_ip:
            self.query_history[user_ip].append({
                'query': query_clean,
                'timestamp': time.time()
            })
            
            # Keep only last 50 queries per user
            if len(self.query_history[user_ip]) > 50:
                self.query_history[user_ip] = self.query_history[user_ip][-50:]
    
    def get_user_history(self, user_ip: str, limit: int = 10) -> List[str]:
        """
        Get user's recent search history (privacy-safe)
        """
        if user_ip not in self.query_history:
            return []
        
        # Get recent queries
        recent_queries = self.query_history[user_ip][-limit:]
        return [item['query'] for item in recent_queries]
    
    def get_suggestions_summary(self, query: str) -> Dict[str, any]:
        """
        Get comprehensive suggestions for a query
        """
        return {
            'autocomplete': self.get_autocomplete_suggestions(query, 5),
            'related': self.get_related_searches(query, 6),
            'trending': self.get_trending_searches(5),
            'examples': self.get_search_examples()[:4]
        }


# Global suggestions instance
search_suggestions = SearchSuggestions()

# Example usage
if __name__ == "__main__":
    suggestions = SearchSuggestions()
    
    # Test autocomplete
    print("Autocomplete for 'python':")
    for suggestion in suggestions.get_autocomplete_suggestions('python', 5):
        print(f"  - {suggestion['query']} ({suggestion['type']})")
    
    # Test related searches
    print("\nRelated to 'machine learning':")
    for related in suggestions.get_related_searches('machine learning', 5):
        print(f"  - {related}")
    
    # Test trending
    print("\nTrending searches:")
    for trend in suggestions.get_trending_searches(5):
        print(f"  - {trend['query']} ({trend['trend']})")
    
    # Test examples
    print("\nProgramming examples:")
    for example in suggestions.get_search_examples('programming'):
        print(f"  - {example['query']}: {example['description']}")
