#!/usr/bin/env python3
"""
Simple API Testing Script
Tests core functionality of the AI Concierge Service
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api/v1"

def test_health():
    """Test health endpoint"""
    print("🏥 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✅ Health check passed")
        return True
    else:
        print(f"❌ Health check failed: {response.status_code}")
        return False

def test_restaurant_search():
    """Test restaurant search"""
    print("\n🍽️  Testing restaurant search...")
    response = requests.get(
        f"{API_URL}/restaurants/search",
        params={
            "cuisine": "Italian",
            "location": "Washington, DC",
            "limit": 5
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {data['total']} restaurants")
        if data['restaurants']:
            print(f"   First result: {data['restaurants'][0]['name']}")
        return True
    else:
        print(f"❌ Restaurant search failed: {response.status_code}")
        return False

def test_chat():
    """Test chat endpoint"""
    print("\n💬 Testing chat endpoint...")
    response = requests.post(
        f"{API_URL}/chat",
        json={
            "message": "Find me Italian restaurants"
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Chat response received")
        print(f"   Intent: {data.get('intent', 'N/A')}")
        print(f"   Message preview: {data['message'][:100]}...")
        return True
    else:
        print(f"❌ Chat failed: {response.status_code}")
        return False

def test_recommendations():
    """Test recommendations endpoint"""
    print("\n⭐ Testing recommendations...")
    response = requests.post(
        f"{API_URL}/chat/recommendations",
        json={
            "occasion": "romantic",
            "cuisine_preference": "Italian",
            "party_size": 2
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Recommendations received")
        print(f"   Suggested {len(data['restaurants'])} restaurants")
        print(f"   Reasoning preview: {data['reasoning'][:100]}...")
        return True
    else:
        print(f"❌ Recommendations failed: {response.status_code}")
        return False

def test_booking_creation():
    """Test booking creation"""
    print("\n📅 Testing booking creation...")
    
    # Use tomorrow at 7 PM
    booking_date = datetime.now() + timedelta(days=1)
    booking_date = booking_date.replace(hour=19, minute=0, second=0, microsecond=0)
    
    response = requests.post(
        f"{API_URL}/bookings",
        json={
            "restaurant_id": "mock-1",
            "booking_date": booking_date.isoformat(),
            "party_size": 2,
            "occasion": "test booking"
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Booking created successfully")
        print(f"   Confirmation: {data['confirmation_code']}")
        print(f"   Status: {data['status']}")
        return data['id']
    else:
        print(f"❌ Booking creation failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None

def test_booking_list():
    """Test listing bookings"""
    print("\n📋 Testing booking list...")
    response = requests.get(f"{API_URL}/bookings")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Retrieved {data['total']} bookings")
        return True
    else:
        print(f"❌ Booking list failed: {response.status_code}")
        return False

def test_user_preferences():
    """Test user preferences"""
    print("\n👤 Testing user preferences...")
    
    # Update preferences
    response = requests.put(
        f"{API_URL}/users/preferences",
        json={
            "favorite_cuisines": ["Italian", "Japanese"],
            "dietary_restrictions": ["vegetarian"],
            "price_preference": "moderate"
        }
    )
    
    if response.status_code == 200:
        print("✅ User preferences updated")
        
        # Get preferences
        response = requests.get(f"{API_URL}/users/preferences")
        if response.status_code == 200:
            data = response.json()
            print(f"   Favorite cuisines: {data['favorite_cuisines']}")
            return True
    
    print(f"❌ User preferences test failed")
    return False

def run_all_tests():
    """Run all API tests"""
    print("=" * 60)
    print("🧪 AI Concierge Service - API Test Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_health()))
    results.append(("Restaurant Search", test_restaurant_search()))
    results.append(("Chat", test_chat()))
    results.append(("Recommendations", test_recommendations()))
    results.append(("Booking Creation", test_booking_creation() is not None))
    results.append(("Booking List", test_booking_list()))
    results.append(("User Preferences", test_user_preferences()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = run_all_tests()
        exit(0 if success else 1)
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("Make sure the server is running at http://localhost:8000")
        print("\nStart the server with:")
        print("  ./run.sh")
        print("or")
        print("  python -m uvicorn app.main:app --reload")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        exit(1)
