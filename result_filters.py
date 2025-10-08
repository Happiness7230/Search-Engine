import re
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta
from urllib.parse import urlparse

class ResultFilters:
    """
    Advanced result filtering system for search results
    """
    
    def __init__(self):
        # Domain categories
        self.domain_categories = {
            'academic': ['.edu', 'arxiv.org', 'scholar.google.com', 'researchgate.net', 'jstor.org'],
            'news': ['cnn.com', 'bbc.com', 'reuters.com', 'nytimes.com', 'theguardian.com', 'npr.org'],
            'technical': ['github.com', 'stackoverflow.com', 'docs.python.org', 'developer.mozilla.org'],
            'commercial': ['amazon.com', 'ebay.com', 'walmart.com', 'target.com', 'shop.com'],
            'social': ['twitter.com', 'facebook.com', 'linkedin.com', 'reddit.com', 'youtube.com'],
            'reference': ['wikipedia.org', 'britannica.com', 'merriam-webster.com', 'dictionary.com']
        }
        
        # File type patterns
        self.file_types = {
            'pdf': r'\.pdf$',
            'doc': r'\.(doc|docx)$',
            'ppt': r'\.(ppt|pptx)$',
            'xls': r'\.(xls|xlsx)$',
            'txt': r'\.txt$',
            'html': r'\.html?$',
            'xml': r'\.xml$',
            'json': r'\.json$',
            'csv': r'\.csv$',
            'zip': r'\.(zip|rar|7z)$',
            'image': r'\.(jpg|jpeg|png|gif|bmp|svg)$',
            'video': r'\.(mp4|avi|mov|wmv|flv|webm)$',
            'audio': r'\.(mp3|wav|flac|aac|ogg)$'
        }
        
        # Language detection patterns
        self.language_patterns = {
            'english': r'\b(the|and|or|but|in|on|at|to|for|of|with|by)\b',
            'spanish': r'\b(el|la|de|que|y|a|en|un|es|se|no|te|lo|le|da|su|por|son|con|para|al|del|los|las)\b',
            'french': r'\b(le|la|de|et|à|un|il|que|ne|se|ce|pas|tout|une|en|du|des|les|pour|avec)\b',
            'german': r'\b(der|die|und|in|den|von|zu|das|mit|sich|des|auf|für|ist|im|dem|nicht|ein|eine|als|auch)\b',
            'chinese': r'[\u4e00-\u9fff]',
            'japanese': r'[\u3040-\u309f\u30a0-\u30ff]',
            'korean': r'[\uac00-\ud7af]',
            'arabic': r'[\u0600-\u06ff]',
            'russian': r'[\u0400-\u04ff]'
        }
    
    def filter_by_domain(self, results: List[Dict], domains: List[str], exclude: bool = False) -> List[Dict]:
        """
        Filter results by domain
        """
        filtered = []
        for result in results:
            url = result.get('url', '').lower()
            domain_match = any(domain.lower() in url for domain in domains)
            
            if exclude:
                if not domain_match:
                    filtered.append(result)
            else:
                if domain_match:
                    filtered.append(result)
        
        return filtered
    
    def filter_by_domain_category(self, results: List[Dict], category: str, exclude: bool = False) -> List[Dict]:
        """
        Filter results by domain category
        """
        if category not in self.domain_categories:
            return results
        
        return self.filter_by_domain(results, self.domain_categories[category], exclude)
    
    def filter_by_file_type(self, results: List[Dict], file_type: str, exclude: bool = False) -> List[Dict]:
        """
        Filter results by file type
        """
        if file_type not in self.file_types:
            return results
        
        pattern = self.file_types[file_type]
        filtered = []
        
        for result in results:
            url = result.get('url', '').lower()
            has_file_type = bool(re.search(pattern, url, re.IGNORECASE))
            
            if exclude:
                if not has_file_type:
                    filtered.append(result)
            else:
                if has_file_type:
                    filtered.append(result)
        
        return filtered
    
    def filter_by_language(self, results: List[Dict], language: str, exclude: bool = False) -> List[Dict]:
        """
        Filter results by detected language
        """
        if language not in self.language_patterns:
            return results
        
        pattern = self.language_patterns[language]
        filtered = []
        
        for result in results:
            text = f"{result.get('title', '')} {result.get('snippet', '')}"
            has_language = bool(re.search(pattern, text, re.IGNORECASE))
            
            if exclude:
                if not has_language:
                    filtered.append(result)
            else:
                if has_language:
                    filtered.append(result)
        
        return filtered
    
    def filter_by_date_range(self, results: List[Dict], start_date: str, end_date: str = None) -> List[Dict]:
        """
        Filter results by date range (if timestamp available)
        """
        try:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00')) if end_date else datetime.now()
            
            filtered = []
            for result in results:
                timestamp = result.get('timestamp')
                if timestamp:
                    try:
                        result_dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        if start_dt <= result_dt <= end_dt:
                            filtered.append(result)
                    except:
                        # If timestamp parsing fails, include the result
                        filtered.append(result)
                else:
                    # If no timestamp, include the result
                    filtered.append(result)
            
            return filtered
        except:
            return results
    
    def filter_by_score_range(self, results: List[Dict], min_score: float, max_score: float = None) -> List[Dict]:
        """
        Filter results by ranking score range
        """
        filtered = []
        for result in results:
            score = result.get('ranking_score', result.get('custom_score', 0))
            if max_score:
                if min_score <= score <= max_score:
                    filtered.append(result)
            else:
                if score >= min_score:
                    filtered.append(result)
        
        return filtered
    
    def filter_by_keywords(self, results: List[Dict], keywords: List[str], 
                          match_all: bool = False, exclude: bool = False) -> List[Dict]:
        """
        Filter results by keywords in title or snippet
        """
        filtered = []
        for result in results:
            text = f"{result.get('title', '')} {result.get('snippet', '')}".lower()
            
            if match_all:
                has_keywords = all(keyword.lower() in text for keyword in keywords)
            else:
                has_keywords = any(keyword.lower() in text for keyword in keywords)
            
            if exclude:
                if not has_keywords:
                    filtered.append(result)
            else:
                if has_keywords:
                    filtered.append(result)
        
        return filtered
    
    def filter_by_url_pattern(self, results: List[Dict], pattern: str, exclude: bool = False) -> List[Dict]:
        """
        Filter results by URL pattern (regex)
        """
        try:
            regex = re.compile(pattern, re.IGNORECASE)
            filtered = []
            
            for result in results:
                url = result.get('url', '')
                matches = bool(regex.search(url))
                
                if exclude:
                    if not matches:
                        filtered.append(result)
                else:
                    if matches:
                        filtered.append(result)
            
            return filtered
        except:
            return results
    
    def apply_filters(self, results: List[Dict], filters: Dict[str, any]) -> List[Dict]:
        """
        Apply multiple filters to results
        """
        filtered_results = results.copy()
        
        # Domain filters
        if 'domains' in filters:
            domains = filters['domains']
            exclude = filters.get('exclude_domains', False)
            filtered_results = self.filter_by_domain(filtered_results, domains, exclude)
        
        # Domain category filters
        if 'domain_category' in filters:
            category = filters['domain_category']
            exclude = filters.get('exclude_category', False)
            filtered_results = self.filter_by_domain_category(filtered_results, category, exclude)
        
        # File type filters
        if 'file_type' in filters:
            file_type = filters['file_type']
            exclude = filters.get('exclude_file_type', False)
            filtered_results = self.filter_by_file_type(filtered_results, file_type, exclude)
        
        # Language filters
        if 'language' in filters:
            language = filters['language']
            exclude = filters.get('exclude_language', False)
            filtered_results = self.filter_by_language(filtered_results, language, exclude)
        
        # Date range filters
        if 'date_range' in filters:
            date_range = filters['date_range']
            start_date = date_range.get('start')
            end_date = date_range.get('end')
            filtered_results = self.filter_by_date_range(filtered_results, start_date, end_date)
        
        # Score range filters
        if 'score_range' in filters:
            score_range = filters['score_range']
            min_score = score_range.get('min', 0)
            max_score = score_range.get('max')
            filtered_results = self.filter_by_score_range(filtered_results, min_score, max_score)
        
        # Keyword filters
        if 'keywords' in filters:
            keywords = filters['keywords']
            match_all = filters.get('match_all_keywords', False)
            exclude = filters.get('exclude_keywords', False)
            filtered_results = self.filter_by_keywords(filtered_results, keywords, match_all, exclude)
        
        # URL pattern filters
        if 'url_pattern' in filters:
            pattern = filters['url_pattern']
            exclude = filters.get('exclude_url_pattern', False)
            filtered_results = self.filter_by_url_pattern(filtered_results, pattern, exclude)
        
        return filtered_results
    
    def get_filter_options(self) -> Dict[str, any]:
        """
        Get available filter options
        """
        return {
            'domain_categories': list(self.domain_categories.keys()),
            'file_types': list(self.file_types.keys()),
            'languages': list(self.language_patterns.keys()),
            'score_ranges': [
                {'label': 'High Quality (8.0+)', 'min': 8.0, 'max': 10.0},
                {'label': 'Good Quality (6.0-8.0)', 'min': 6.0, 'max': 8.0},
                {'label': 'Average Quality (4.0-6.0)', 'min': 4.0, 'max': 6.0},
                {'label': 'Low Quality (0-4.0)', 'min': 0.0, 'max': 4.0}
            ]
        }
    
    def get_filter_stats(self, results: List[Dict]) -> Dict[str, any]:
        """
        Get statistics about the results for filter suggestions
        """
        stats = {
            'total_results': len(results),
            'domain_categories': {},
            'file_types': {},
            'languages': {},
            'score_distribution': {'high': 0, 'medium': 0, 'low': 0}
        }
        
        for result in results:
            url = result.get('url', '').lower()
            text = f"{result.get('title', '')} {result.get('snippet', '')}"
            score = result.get('ranking_score', result.get('custom_score', 0))
            
            # Domain categories
            for category, domains in self.domain_categories.items():
                if any(domain in url for domain in domains):
                    stats['domain_categories'][category] = stats['domain_categories'].get(category, 0) + 1
            
            # File types
            for file_type, pattern in self.file_types.items():
                if re.search(pattern, url, re.IGNORECASE):
                    stats['file_types'][file_type] = stats['file_types'].get(file_type, 0) + 1
            
            # Languages
            for language, pattern in self.language_patterns.items():
                if re.search(pattern, text, re.IGNORECASE):
                    stats['languages'][language] = stats['languages'].get(language, 0) + 1
            
            # Score distribution
            if score >= 7.0:
                stats['score_distribution']['high'] += 1
            elif score >= 4.0:
                stats['score_distribution']['medium'] += 1
            else:
                stats['score_distribution']['low'] += 1
        
        return stats


# Example usage
if __name__ == "__main__":
    filters = ResultFilters()
    
    # Sample results
    sample_results = [
        {
            'title': 'Python Tutorial - Learn Python Programming',
            'url': 'https://docs.python.org/3/tutorial/',
            'snippet': 'This tutorial introduces the reader informally to the basic concepts and features of the Python language.',
            'ranking_score': 8.5,
            'timestamp': '2024-01-15T10:00:00Z'
        },
        {
            'title': 'JavaScript Guide - MDN Web Docs',
            'url': 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide',
            'snippet': 'The JavaScript Guide shows you how to use JavaScript and gives an overview of the language.',
            'ranking_score': 7.8,
            'timestamp': '2024-01-14T15:30:00Z'
        },
        {
            'title': 'Machine Learning Research Paper',
            'url': 'https://arxiv.org/pdf/2024.01234.pdf',
            'snippet': 'A comprehensive study on neural networks and deep learning algorithms.',
            'ranking_score': 9.2,
            'timestamp': '2024-01-13T09:15:00Z'
        }
    ]
    
    # Test filters
    print("Original results:", len(sample_results))
    
    # Filter by domain category
    academic_results = filters.filter_by_domain_category(sample_results, 'academic')
    print("Academic results:", len(academic_results))
    
    # Filter by file type
    pdf_results = filters.filter_by_file_type(sample_results, 'pdf')
    print("PDF results:", len(pdf_results))
    
    # Filter by score
    high_quality = filters.filter_by_score_range(sample_results, 8.0)
    print("High quality results:", len(high_quality))
    
    # Get filter stats
    stats = filters.get_filter_stats(sample_results)
    print("Filter stats:", stats)
