from typing import List, Dict
from datetime import datetime
from collections import Counter
import re
from urllib.parse import urlparse
import math

class SmartRanking:
    """
    Advanced ranking algorithm that goes beyond simple position-based scoring
    """
    
    def __init__(self):
        # Domain authority scores (you can expand this)
        self.domain_authority = {
            'wikipedia.org': 0.95,
            'github.com': 0.90,
            'stackoverflow.com': 0.90,
            'arxiv.org': 0.95,
            'nature.com': 0.95,
            'science.org': 0.95,
            'nytimes.com': 0.85,
            'bbc.com': 0.85,
            'reuters.com': 0.85,
            'theguardian.com': 0.80,
            'docs.python.org': 0.90,
            'developer.mozilla.org': 0.90,
        }
        
        # Spam/low-quality domain penalties
        self.spam_domains = [
            'content-farm', 'clickbait', 'spam', 'ads'
        ]
        
    def extract_domain(self, url: str) -> str:
        """Extract clean domain from URL"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            # Remove www.
            if domain.startswith('www.'):
                domain = domain[4:]
            return domain
        except:
            return ""
    
    def calculate_consensus_score(self, result: Dict) -> float:
        """
        Cross-reference bonus: How many search engines agree?
        This is YOUR unique advantage - multiple sources!
        """
        num_sources = len(result.get('sources', []))
        
        if num_sources >= 3:
            return 25.0  # Strong consensus - all engines agree
        elif num_sources == 2:
            return 15.0  # Moderate consensus
        else:
            return 0.0   # Single source
    
    def calculate_position_score(self, result: Dict) -> float:
        """
        Average position across search engines
        Better position = higher score
        """
        positions = result.get('positions', {})
        if not positions:
            return 0.0
        
        # Calculate harmonic mean (better for averaging rankings)
        harmonic_mean = len(positions) / sum(1/p for p in positions.values())
        
        # Convert to score (position 1 = ~20 points, position 10 = ~5 points)
        score = 20 / math.sqrt(harmonic_mean)
        return min(score, 20)  # Cap at 20
    
    def calculate_diversity_penalty(self, result: Dict, all_results: List[Dict]) -> float:
        """
        Penalize results from over-represented domains
        Encourages diversity in search results
        """
        current_domain = self.extract_domain(result['url'])
        
        # Count how many results are from the same domain
        domain_count = sum(
            1 for r in all_results 
            if self.extract_domain(r['url']) == current_domain
        )
        
        # Penalty increases with more results from same domain
        if domain_count > 3:
            return -10.0
        elif domain_count > 2:
            return -5.0
        elif domain_count > 1:
            return -2.0
        return 0.0
    
    def calculate_authority_score(self, result: Dict) -> float:
        """
        Domain authority and trustworthiness
        """
        domain = self.extract_domain(result['url'])
        
        # Check if it's a known authoritative domain
        if domain in self.domain_authority:
            return self.domain_authority[domain] * 10  # Up to 9.5 points
        
        # Check for .edu or .gov (generally trustworthy)
        if domain.endswith('.edu'):
            return 8.0
        elif domain.endswith('.gov'):
            return 9.0
        
        # Check for spam indicators
        for spam_term in self.spam_domains:
            if spam_term in domain:
                return -15.0  # Heavy penalty
        
        return 5.0  # Neutral score for unknown domains
    
    def calculate_content_quality_score(self, result: Dict) -> float:
        """
        Assess content quality from title and snippet
        """
        score = 0.0
        
        title = result.get('title', '').lower()
        snippet = result.get('snippet', '').lower()
        
        # Title quality
        title_length = len(result.get('title', ''))
        if 30 <= title_length <= 70:  # Optimal title length
            score += 3.0
        elif title_length < 10:  # Too short
            score -= 2.0
        
        # Snippet quality
        snippet_length = len(snippet)
        if 100 <= snippet_length <= 300:  # Good snippet length
            score += 2.0
        
        # Check for clickbait indicators
        clickbait_terms = [
            'you won\'t believe', 'shocking', 'one weird trick',
            'doctors hate', 'this one trick', 'click here'
        ]
        for term in clickbait_terms:
            if term in title or term in snippet:
                score -= 5.0
        
        # Check for quality indicators
        quality_indicators = [
            'research', 'study', 'analysis', 'comprehensive',
            'guide', 'tutorial', 'documentation', 'explained'
        ]
        for indicator in quality_indicators:
            if indicator in title or indicator in snippet:
                score += 1.5
        
        return score
    
    def calculate_relevance_score(self, result: Dict, query: str) -> float:
        """
        How relevant is the result to the query?
        """
        score = 0.0
        
        query_terms = set(query.lower().split())
        title = result.get('title', '').lower()
        snippet = result.get('snippet', '').lower()
        url = result['url'].lower()
        
        # Count query term matches in title (most important)
        title_matches = sum(1 for term in query_terms if term in title)
        score += title_matches * 3.0
        
        # Count query term matches in snippet
        snippet_matches = sum(1 for term in query_terms if term in snippet)
        score += snippet_matches * 1.5
        
        # Exact phrase match bonus
        if query.lower() in title:
            score += 8.0
        elif query.lower() in snippet:
            score += 4.0
        
        # URL contains query terms
        url_matches = sum(1 for term in query_terms if term in url)
        score += url_matches * 1.0
        
        return score
    
    def calculate_freshness_score(self, result: Dict) -> float:
        """
        Bonus for fresh content (if timestamp available)
        """
        # For now, return 0 as we don't have timestamps from search APIs
        # You can implement this if you add date extraction
        return 0.0
    
    def detect_result_type(self, result: Dict) -> str:
        """
        Detect what type of result this is
        """
        url = result['url'].lower()
        title = result.get('title', '').lower()
        
        if any(x in url for x in ['github.com', 'gitlab.com', 'bitbucket.org']):
            return 'code_repository'
        elif any(x in url for x in ['stackoverflow.com', 'stackexchange.com']):
            return 'qa_forum'
        elif any(x in url for x in ['youtube.com', 'vimeo.com']):
            return 'video'
        elif any(x in url for x in ['wikipedia.org', 'britannica.com']):
            return 'encyclopedia'
        elif any(x in url for x in ['.edu', 'arxiv.org', 'scholar']):
            return 'academic'
        elif any(x in url for x in ['news', 'nytimes', 'bbc', 'cnn', 'reuters']):
            return 'news'
        elif 'pdf' in url:
            return 'pdf'
        else:
            return 'general'
    
    def apply_query_intent_boost(self, result: Dict, query: str) -> float:
        """
        Boost results based on query intent
        """
        score = 0.0
        query_lower = query.lower()
        result_type = self.detect_result_type(result)
        
        # Learning intent
        if any(word in query_lower for word in ['how to', 'tutorial', 'learn', 'guide']):
            if result_type in ['code_repository', 'qa_forum']:
                score += 5.0
        
        # Research intent
        if any(word in query_lower for word in ['research', 'study', 'paper', 'analysis']):
            if result_type == 'academic':
                score += 8.0
        
        # News intent
        if any(word in query_lower for word in ['news', 'latest', 'today', 'recent']):
            if result_type == 'news':
                score += 7.0
        
        # Definition intent
        if any(word in query_lower for word in ['what is', 'define', 'definition']):
            if result_type == 'encyclopedia':
                score += 6.0
        
        # Video intent
        if any(word in query_lower for word in ['video', 'watch', 'tutorial']):
            if result_type == 'video':
                score += 5.0
        
        return score
    
    def calculate_final_score(self, result: Dict, query: str, all_results: List[Dict]) -> float:
        """
        Master scoring function - combines all factors
        """
        score = 0.0
        
        # Factor 1: Cross-engine consensus (YOUR ADVANTAGE!)
        score += self.calculate_consensus_score(result)
        
        # Factor 2: Position across search engines
        score += self.calculate_position_score(result)
        
        # Factor 3: Domain authority
        score += self.calculate_authority_score(result)
        
        # Factor 4: Content quality
        score += self.calculate_content_quality_score(result)
        
        # Factor 5: Relevance to query
        score += self.calculate_relevance_score(result, query)
        
        # Factor 6: Query intent matching
        score += self.apply_query_intent_boost(result, query)
        
        # Factor 7: Diversity penalty (applied later, after all scores)
        # We'll apply this in the ranking function
        
        # Factor 8: Freshness (if available)
        score += self.calculate_freshness_score(result)
        
        return score
    
    def rank_results(self, results: List[Dict], query: str) -> List[Dict]:
        """
        Apply comprehensive ranking algorithm
        """
        if not results:
            return []
        
        # Calculate initial scores
        for result in results:
            result['ranking_score'] = self.calculate_final_score(result, query, results)
            result['result_type'] = self.detect_result_type(result)
        
        # Sort by score
        ranked = sorted(results, key=lambda x: x['ranking_score'], reverse=True)
        
        # Apply diversity penalties after initial ranking
        for i, result in enumerate(ranked):
            diversity_penalty = self.calculate_diversity_penalty(result, ranked[:i+1])
            result['ranking_score'] += diversity_penalty
            result['diversity_penalty'] = diversity_penalty
        
        # Re-sort after diversity penalties
        ranked = sorted(ranked, key=lambda x: x['ranking_score'], reverse=True)
        
        # Add ranking position
        for i, result in enumerate(ranked, 1):
            result['final_rank'] = i
        
        return ranked
    
    def explain_ranking(self, result: Dict) -> Dict:
        """
        Explain why this result was ranked where it is
        (Transparency feature)
        """
        return {
            'final_score': result.get('ranking_score', 0),
            'rank': result.get('final_rank', 0),
            'factors': {
                'consensus': f"{len(result.get('sources', []))} search engines",
                'authority': self.extract_domain(result['url']),
                'type': result.get('result_type', 'unknown'),
                'diversity_penalty': result.get('diversity_penalty', 0)
            }
        }


# Example usage and testing
if __name__ == "__main__":
    ranker = SmartRanking()
    
    # Test with sample results
    test_results = [
        {
            'title': 'Python Tutorial - Learn Python Programming',
            'url': 'https://docs.python.org/3/tutorial/',
            'snippet': 'This tutorial introduces the reader informally to the basic concepts and features of the Python language.',
            'sources': ['DuckDuckGo', 'Bing'],
            'positions': {'DuckDuckGo': 2, 'Bing': 1}
        },
        {
            'title': 'Python For Beginners | Python.org',
            'url': 'https://www.python.org/about/gettingstarted/',
            'snippet': 'Learn how to get started with Python programming language.',
            'sources': ['DuckDuckGo'],
            'positions': {'DuckDuckGo': 5}
        },
        {
            'title': 'Learn Python - Free Interactive Python Tutorial',
            'url': 'https://www.learnpython.org/',
            'snippet': 'Welcome to the LearnPython.org interactive Python tutorial.',
            'sources': ['DuckDuckGo', 'Bing', 'Brave'],
            'positions': {'DuckDuckGo': 3, 'Bing': 2, 'Brave': 1}
        }
    ]
    
    query = "how to learn python programming"
    
    ranked = ranker.rank_results(test_results, query)
    
    print("Ranking Results for:", query)
    print("=" * 70)
    
    for result in ranked:
        print(f"\nRank #{result['final_rank']}")
        print(f"Title: {result['title']}")
        print(f"Score: {result['ranking_score']:.2f}")
        print(f"Sources: {', '.join(result['sources'])}")
        print(f"Type: {result['result_type']}")
        
        explanation = ranker.explain_ranking(result)
        print(f"Explanation: {explanation}")