#!/usr/bin/env python3
"""
Comprehensive test suite for PrivSearch production features
"""

import requests
import json
import time
import sys
from typing import Dict, List, Any

BASE_URL = "http://localhost:5000"

class PrivSearchTester:
    """
    Comprehensive test suite for PrivSearch
    """
    
    def __init__(self):
        self.test_results = []
        self.total_tests = 0
        self.passed_tests = 0
    
    def run_test(self, test_name: str, test_func) -> bool:
        """Run a single test"""
        self.total_tests += 1
        print(f"\n🧪 Testing: {test_name}")
        
        try:
            result = test_func()
            if result:
                print(f"✅ {test_name} - PASSED")
                self.passed_tests += 1
                self.test_results.append({'name': test_name, 'status': 'PASSED'})
                return True
            else:
                print(f"❌ {test_name} - FAILED")
                self.test_results.append({'name': test_name, 'status': 'FAILED'})
                return False
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {e}")
            self.test_results.append({'name': test_name, 'status': 'ERROR', 'error': str(e)})
            return False
    
    def test_server_health(self) -> bool:
        """Test basic server health"""
        try:
            response = requests.get(f"{BASE_URL}/test", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_basic_search(self) -> bool:
        """Test basic search functionality"""
        try:
            response = requests.post(f"{BASE_URL}/search", json={
                "query": "python programming tutorial",
                "categorize": True,
                "max_results": 10
            }, timeout=10)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            return 'total_results' in data and 'performance' in data
        except:
            return False
    
    def test_advanced_search(self) -> bool:
        """Test advanced search with filters"""
        try:
            response = requests.post(f"{BASE_URL}/search", json={
                "query": "machine learning tutorial",
                "categorize": True,
                "max_results": 20,
                "filters": {
                    "domain_category": "technical",
                    "min_score": 6.0
                },
                "intent": "academic"
            }, timeout=15)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            return 'query_analysis' in data and 'performance' in data
        except:
            return False
    
    def test_suggestions(self) -> bool:
        """Test search suggestions"""
        try:
            response = requests.post(f"{BASE_URL}/suggestions", json={
                "query": "python"
            }, timeout=5)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            return 'suggestions' in data
        except:
            return False
    
    def test_examples(self) -> bool:
        """Test search examples"""
        try:
            response = requests.get(f"{BASE_URL}/examples", timeout=5)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            return 'examples' in data and len(data['examples']) > 0
        except:
            return False
    
    def test_query_parsing(self) -> bool:
        """Test advanced query parsing"""
        try:
            test_queries = [
                '"machine learning" tutorial',
                'python programming -java',
                'site:github.com react hooks'
            ]
            
            for query in test_queries:
                response = requests.post(f"{BASE_URL}/parse-query", json={
                    "query": query
                }, timeout=5)
                
                if response.status_code != 200:
                    return False
                
                data = response.json()
                if 'intent' not in data or 'operators' not in data:
                    return False
            
            return True
        except:
            return False
    
    def test_trending(self) -> bool:
        """Test trending searches"""
        try:
            response = requests.get(f"{BASE_URL}/trending", timeout=5)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            return 'trending' in data
        except:
            return False
    
    def test_health_monitoring(self) -> bool:
        """Test health monitoring"""
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=10)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            required_fields = ['overall_status', 'health_score', 'system', 'search_engines']
            return all(field in data for field in required_fields)
        except:
            return False
    
    def test_analytics(self) -> bool:
        """Test analytics endpoints"""
        try:
            # Test main analytics
            response = requests.get(f"{BASE_URL}/analytics", timeout=5)
            if response.status_code != 200:
                return False
            
            # Test performance analytics
            response = requests.get(f"{BASE_URL}/analytics/performance", timeout=5)
            if response.status_code != 200:
                return False
            
            # Test behavior analytics
            response = requests.get(f"{BASE_URL}/analytics/behavior", timeout=5)
            if response.status_code != 200:
                return False
            
            # Test trending analytics
            response = requests.get(f"{BASE_URL}/analytics/trending", timeout=5)
            if response.status_code != 200:
                return False
            
            return True
        except:
            return False
    
    def test_monitoring(self) -> bool:
        """Test monitoring endpoints"""
        try:
            # Test system metrics
            response = requests.get(f"{BASE_URL}/monitoring/metrics", timeout=5)
            if response.status_code != 200:
                return False
            
            # Test monitoring summary
            response = requests.get(f"{BASE_URL}/monitoring/summary", timeout=5)
            if response.status_code != 200:
                return False
            
            return True
        except:
            return False
    
    def test_cache_management(self) -> bool:
        """Test cache management"""
        try:
            # Test cache clear
            response = requests.post(f"{BASE_URL}/cache/clear", timeout=5)
            if response.status_code != 200:
                return False
            
            # Test cache cleanup
            response = requests.post(f"{BASE_URL}/cache/cleanup", timeout=5)
            if response.status_code != 200:
                return False
            
            return True
        except:
            return False
    
    def test_stats(self) -> bool:
        """Test statistics endpoint"""
        try:
            response = requests.get(f"{BASE_URL}/stats", timeout=5)
            
            if response.status_code != 200:
                return False
            
            data = response.json()
            required_fields = ['performance', 'cache']
            return all(field in data for field in required_fields)
        except:
            return False
    
    def test_advanced_ui(self) -> bool:
        """Test advanced UI endpoint"""
        try:
            response = requests.get(f"{BASE_URL}/advanced", timeout=5)
            
            if response.status_code != 200:
                return False
            
            # Check if it returns HTML
            return 'html' in response.text.lower()
        except:
            return False
    
    def test_performance_under_load(self) -> bool:
        """Test performance under light load"""
        try:
            print("   Running 5 concurrent searches...")
            
            import threading
            import queue
            
            results = queue.Queue()
            
            def search_worker():
                try:
                    response = requests.post(f"{BASE_URL}/search", json={
                        "query": "test query",
                        "max_results": 5
                    }, timeout=10)
                    results.put(response.status_code == 200)
                except:
                    results.put(False)
            
            # Start 5 concurrent searches
            threads = []
            for i in range(5):
                thread = threading.Thread(target=search_worker)
                thread.start()
                threads.append(thread)
            
            # Wait for all to complete
            for thread in threads:
                thread.join()
            
            # Check results
            success_count = 0
            while not results.empty():
                if results.get():
                    success_count += 1
            
            return success_count >= 4  # At least 4 out of 5 should succeed
        except:
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting PrivSearch Production Test Suite")
        print("=" * 60)
        
        # Wait for server to be ready
        print("⏳ Waiting for server to be ready...")
        time.sleep(3)
        
        # Test server health first
        if not self.test_server_health():
            print("❌ Server is not responding. Make sure PrivSearch is running on http://localhost:5000")
            return
        
        print("✅ Server is responding, starting tests...")
        
        # Core functionality tests
        self.run_test("Basic Search", self.test_basic_search)
        self.run_test("Advanced Search", self.test_advanced_search)
        self.run_test("Search Suggestions", self.test_suggestions)
        self.run_test("Search Examples", self.test_examples)
        self.run_test("Query Parsing", self.test_query_parsing)
        self.run_test("Trending Searches", self.test_trending)
        
        # Monitoring and analytics tests
        self.run_test("Health Monitoring", self.test_health_monitoring)
        self.run_test("Analytics Dashboard", self.test_analytics)
        self.run_test("System Monitoring", self.test_monitoring)
        self.run_test("Cache Management", self.test_cache_management)
        self.run_test("Statistics", self.test_stats)
        
        # UI and performance tests
        self.run_test("Advanced UI", self.test_advanced_ui)
        self.run_test("Performance Under Load", self.test_performance_under_load)
        
        # Print results
        self.print_results()
    
    def print_results(self):
        """Print test results summary"""
        print("\n" + "=" * 60)
        print("🏁 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        print(f"Total Tests: {self.total_tests}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.total_tests - self.passed_tests}")
        print(f"Success Rate: {(self.passed_tests / self.total_tests * 100):.1f}%")
        
        if self.passed_tests == self.total_tests:
            print("\n🎉 ALL TESTS PASSED! PrivSearch is production-ready!")
        else:
            print(f"\n⚠️  {self.total_tests - self.passed_tests} tests failed. Check the output above for details.")
        
        # Show failed tests
        failed_tests = [test for test in self.test_results if test['status'] != 'PASSED']
        if failed_tests:
            print("\n❌ Failed Tests:")
            for test in failed_tests:
                print(f"   - {test['name']}: {test['status']}")
                if 'error' in test:
                    print(f"     Error: {test['error']}")

def main():
    """Main test function"""
    tester = PrivSearchTester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()
