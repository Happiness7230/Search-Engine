import re
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

class AdvancedQueryParser:
    """
    Advanced query parser that supports various search operators and filters
    """
    
    def __init__(self):
        # Define search operators
        self.operators = {
            'exact_phrase': r'"([^"]+)"',  # "exact phrase"
            'exclude': r'-(\S+)',          # -exclude_term
            'site_specific': r'site:(\S+)', # site:example.com
            'file_type': r'filetype:(\S+)', # filetype:pdf
            'date_range': r'date:(\d{4}-\d{2}-\d{2})', # date:2023-01-01
            'language': r'lang:(\w+)',     # lang:en
            'intitle': r'intitle:(\S+)',   # intitle:keyword
            'inurl': r'inurl:(\S+)',       # inurl:keyword
            'related': r'related:(\S+)',   # related:example.com
        }
        
        # Define search intents
        self.intent_patterns = {
            'definition': [r'what is', r'define', r'definition of', r'meaning of'],
            'how_to': [r'how to', r'how do i', r'tutorial', r'guide'],
            'comparison': [r'vs', r'versus', r'compare', r'difference between'],
            'news': [r'news', r'latest', r'recent', r'today', r'yesterday'],
            'shopping': [r'buy', r'price', r'cost', r'shop', r'purchase'],
            'academic': [r'research', r'study', r'paper', r'academic', r'scholar'],
            'technical': [r'code', r'programming', r'api', r'documentation', r'github'],
        }
    
    def parse_query(self, query: str) -> Dict[str, any]:
        """
        Parse a search query and extract operators, filters, and intent
        """
        original_query = query.strip()
        parsed = {
            'original_query': original_query,
            'base_query': original_query,
            'operators': {},
            'filters': {},
            'intent': 'general',
            'confidence': 0.0,
            'suggestions': []
        }
        
        # Extract operators
        for operator, pattern in self.operators.items():
            matches = re.findall(pattern, original_query, re.IGNORECASE)
            if matches:
                parsed['operators'][operator] = matches
                # Remove operators from base query
                parsed['base_query'] = re.sub(pattern, '', parsed['base_query'], flags=re.IGNORECASE).strip()
        
        # Clean up base query (remove extra spaces)
        parsed['base_query'] = re.sub(r'\s+', ' ', parsed['base_query']).strip()
        
        # Detect search intent
        intent_result = self.detect_intent(parsed['base_query'])
        parsed['intent'] = intent_result['intent']
        parsed['confidence'] = intent_result['confidence']
        
        # Generate suggestions
        parsed['suggestions'] = self.generate_suggestions(parsed)
        
        return parsed
    
    def detect_intent(self, query: str) -> Dict[str, any]:
        """
        Detect the search intent from the query
        """
        query_lower = query.lower()
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    score += 1
            
            if score > 0:
                intent_scores[intent] = score / len(patterns)
        
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            return {
                'intent': best_intent,
                'confidence': intent_scores[best_intent]
            }
        
        return {'intent': 'general', 'confidence': 0.0}
    
    def generate_suggestions(self, parsed_query: Dict) -> List[str]:
        """
        Generate search suggestions based on the parsed query
        """
        suggestions = []
        base_query = parsed_query['base_query']
        intent = parsed_query['intent']
        
        # Intent-based suggestions
        if intent == 'definition':
            suggestions.extend([
                f'"{base_query}" definition',
                f'what is {base_query}',
                f'{base_query} meaning'
            ])
        elif intent == 'how_to':
            suggestions.extend([
                f'{base_query} tutorial',
                f'{base_query} guide',
                f'how to {base_query} step by step'
            ])
        elif intent == 'comparison':
            suggestions.extend([
                f'{base_query} comparison',
                f'{base_query} vs alternatives',
                f'best {base_query}'
            ])
        elif intent == 'news':
            suggestions.extend([
                f'{base_query} news today',
                f'latest {base_query}',
                f'{base_query} recent updates'
            ])
        elif intent == 'shopping':
            suggestions.extend([
                f'{base_query} price',
                f'buy {base_query}',
                f'{base_query} reviews'
            ])
        elif intent == 'academic':
            suggestions.extend([
                f'{base_query} research paper',
                f'{base_query} study',
                f'{base_query} academic'
            ])
        elif intent == 'technical':
            suggestions.extend([
                f'{base_query} documentation',
                f'{base_query} github',
                f'{base_query} api'
            ])
        
        # Add general suggestions
        if not suggestions:
            suggestions.extend([
                f'{base_query} guide',
                f'{base_query} tutorial',
                f'{base_query} examples'
            ])
        
        return suggestions[:5]  # Limit to 5 suggestions
    
    def build_search_params(self, parsed_query: Dict) -> Dict[str, any]:
        """
        Build search parameters based on parsed query
        """
        params = {
            'query': parsed_query['base_query'],
            'categorize': True,
            'max_results': 20,
            'filters': {},
            'intent': parsed_query['intent']
        }
        
        # Apply filters based on operators
        if 'site_specific' in parsed_query['operators']:
            params['filters']['site'] = parsed_query['operators']['site_specific'][0]
        
        if 'file_type' in parsed_query['operators']:
            params['filters']['filetype'] = parsed_query['operators']['file_type'][0]
        
        if 'date_range' in parsed_query['operators']:
            params['filters']['date'] = parsed_query['operators']['date_range'][0]
        
        if 'language' in parsed_query['operators']:
            params['filters']['language'] = parsed_query['operators']['language'][0]
        
        # Adjust max_results based on intent
        if parsed_query['intent'] in ['academic', 'technical']:
            params['max_results'] = 30
        elif parsed_query['intent'] in ['news', 'shopping']:
            params['max_results'] = 15
        
        return params
    
    def get_query_examples(self) -> List[Dict[str, str]]:
        """
        Get example queries for different search types
        """
        return [
            {
                'query': '"machine learning" tutorial',
                'description': 'Exact phrase search for tutorials',
                'category': 'Technical'
            },
            {
                'query': 'python programming -java',
                'description': 'Search for Python, exclude Java results',
                'category': 'Programming'
            },
            {
                'query': 'site:github.com react hooks',
                'description': 'Search only on GitHub for React hooks',
                'category': 'Development'
            },
            {
                'query': 'filetype:pdf machine learning',
                'description': 'Find PDF documents about machine learning',
                'category': 'Academic'
            },
            {
                'query': 'intitle:python tutorial',
                'description': 'Find pages with "python tutorial" in the title',
                'category': 'Advanced'
            },
            {
                'query': 'what is artificial intelligence',
                'description': 'Definition search for AI',
                'category': 'General'
            },
            {
                'query': 'how to learn python programming',
                'description': 'How-to search for learning Python',
                'category': 'Learning'
            },
            {
                'query': 'python vs javascript comparison',
                'description': 'Comparison search between languages',
                'category': 'Comparison'
            }
        ]


# Example usage and testing
if __name__ == "__main__":
    parser = AdvancedQueryParser()
    
    # Test queries
    test_queries = [
        '"machine learning" tutorial',
        'python programming -java',
        'site:github.com react hooks',
        'what is artificial intelligence',
        'how to learn python programming',
        'python vs javascript comparison'
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        parsed = parser.parse_query(query)
        print(f"Intent: {parsed['intent']} (confidence: {parsed['confidence']:.2f})")
        print(f"Base query: {parsed['base_query']}")
        print(f"Operators: {parsed['operators']}")
        print(f"Suggestions: {parsed['suggestions'][:3]}")
        
        params = parser.build_search_params(parsed)
        print(f"Search params: {params}")
