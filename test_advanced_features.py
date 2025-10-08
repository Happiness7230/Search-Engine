#!/usr/bin/env python3
"""
Test script for advanced search features
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_basic_search():
    """Test basic search functionality"""
    print("🔍 Testing basic search...")
    
    response = requests.post(f"{BASE_URL}/search", json={
        "query": "python programming tutorial",
        "categorize": True,
        "max_results": 10
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Basic search successful: {data.get('total_results', 0)} results")
        print(f"   Search time: {data.get('performance', {}).get('search_time_seconds', 0)}s")
        print(f"   Engines used: {', '.join(data.get('performance', {}).get('engines_used', []))}")
        return True
    else:
        print(f"❌ Basic search failed: {response.status_code}")
        return False

def test_advanced_search():
    """Test advanced search with filters"""
    print("\n🎯 Testing advanced search with filters...")
    
    response = requests.post(f"{BASE_URL}/search", json={
        "query": "machine learning tutorial",
        "categorize": True,
        "max_results": 20,
        "filters": {
            "domain_category": "technical",
            "min_score": 6.0
        },
        "intent": "academic"
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Advanced search successful: {data.get('total_results', 0)} results")
        print(f"   Intent detected: {data.get('query_analysis', {}).get('intent', 'unknown')}")
        print(f"   Confidence: {data.get('query_analysis', {}).get('confidence', 0):.2f}")
        return True
    else:
        print(f"❌ Advanced search failed: {response.status_code}")
        return False

def test_suggestions():
    """Test search suggestions"""
    print("\n💡 Testing search suggestions...")
    
    response = requests.post(f"{BASE_URL}/suggestions", json={
        "query": "python"
    })
    
    if response.status_code == 200:
        data = response.json()
        suggestions = data.get('suggestions', [])
        print(f"✅ Suggestions successful: {len(suggestions)} suggestions")
        for suggestion in suggestions[:3]:
            print(f"   - {suggestion.get('query', '')} ({suggestion.get('type', '')})")
        return True
    else:
        print(f"❌ Suggestions failed: {response.status_code}")
        return False

def test_examples():
    """Test search examples"""
    print("\n📚 Testing search examples...")
    
    response = requests.get(f"{BASE_URL}/examples")
    
    if response.status_code == 200:
        data = response.json()
        examples = data.get('examples', [])
        print(f"✅ Examples successful: {len(examples)} examples")
        for example in examples[:3]:
            print(f"   - {example.get('query', '')}: {example.get('description', '')}")
        return True
    else:
        print(f"❌ Examples failed: {response.status_code}")
        return False

def test_query_parsing():
    """Test advanced query parsing"""
    print("\n🔧 Testing query parsing...")
    
    test_queries = [
        '"machine learning" tutorial',
        'python programming -java',
        'site:github.com react hooks'
    ]
    
    for query in test_queries:
        response = requests.post(f"{BASE_URL}/parse-query", json={
            "query": query
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Query parsing successful for: {query}")
            print(f"   Intent: {data.get('intent', 'unknown')}")
            print(f"   Operators: {list(data.get('operators', {}).keys())}")
        else:
            print(f"❌ Query parsing failed for: {query}")

def test_trending():
    """Test trending searches"""
    print("\n📈 Testing trending searches...")
    
    response = requests.get(f"{BASE_URL}/trending")
    
    if response.status_code == 200:
        data = response.json()
        trending = data.get('trending', [])
        print(f"✅ Trending successful: {len(trending)} trending topics")
        for trend in trending[:3]:
            print(f"   - {trend.get('query', '')} ({trend.get('trend', '')})")
        return True
    else:
        print(f"❌ Trending failed: {response.status_code}")
        return False

def test_stats():
    """Test statistics endpoint"""
    print("\n📊 Testing statistics...")
    
    response = requests.get(f"{BASE_URL}/stats")
    
    if response.status_code == 200:
        data = response.json()
        performance = data.get('performance', {})
        cache = data.get('cache', {})
        print(f"✅ Stats successful:")
        print(f"   Total searches: {performance.get('total_searches', 0)}")
        print(f"   Average search time: {performance.get('average_search_time_seconds', 0)}s")
        print(f"   Cache hit rate: {cache.get('hit_rate_percent', 0)}%")
        return True
    else:
        print(f"❌ Stats failed: {response.status_code}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing PrivSearch Advanced Features")
    print("=" * 50)
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    # Test server health
    try:
        response = requests.get(f"{BASE_URL}/test", timeout=5)
        if response.status_code == 200:
            print("✅ Server is ready!")
        else:
            print("❌ Server not ready")
            return
    except requests.exceptions.RequestException:
        print("❌ Server not accessible. Make sure it's running on http://localhost:5000")
        return
    
    # Run tests
    tests = [
        test_basic_search,
        test_advanced_search,
        test_suggestions,
        test_examples,
        test_query_parsing,
        test_trending,
        test_stats
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
    
    print("\n" + "=" * 50)
    print(f"🏁 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Advanced features are working correctly.")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")

if __name__ == "__main__":
    main()
