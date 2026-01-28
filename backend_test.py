#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Sales Management App
Tests all backend APIs including authentication, CRUD operations, and dashboard stats
"""

import requests
import json
import os
from datetime import datetime
import sys

# Get backend URL from frontend .env file
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('EXPO_PUBLIC_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception as e:
        print(f"Error reading frontend .env: {e}")
        return None

BASE_URL = get_backend_url()
if not BASE_URL:
    print("ERROR: Could not get backend URL from frontend/.env")
    sys.exit(1)

API_BASE = f"{BASE_URL}/api"
print(f"Testing backend at: {API_BASE}")

# Test data
TEST_USER = {
    "email": "john.doe@salescompany.com",
    "password": "SecurePass123!",
    "name": "John Doe"
}

TEST_LEAD = {
    "name": "Sarah Johnson",
    "company": "Tech Innovations Inc",
    "email": "sarah.johnson@techinnovations.com",
    "phone": "+1-555-0123",
    "status": "New",
    "notes": "Interested in our enterprise solution"
}

TEST_DEAL = {
    "title": "Enterprise Software License",
    "lead_name": "Sarah Johnson",
    "company": "Tech Innovations Inc",
    "value": 50000.0,
    "stage": "Prospecting",
    "expected_close_date": "2024-03-15",
    "notes": "High-value enterprise deal"
}

TEST_ACTIVITY = {
    "type": "Call",
    "title": "Initial Discovery Call",
    "description": "Discussed client requirements and pain points",
    "related_to": "lead",
    "related_id": "",  # Will be filled after creating lead
    "related_name": "Sarah Johnson"
}

# Global variables for test data
auth_token = None
user_id = None
created_lead_id = None
created_deal_id = None
created_activity_id = None

def print_test_result(test_name, success, details=""):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} {test_name}")
    if details:
        print(f"    {details}")
    print()

def test_user_registration():
    """Test user registration endpoint"""
    print("=== Testing User Registration ===")
    
    try:
        response = requests.post(f"{API_BASE}/auth/register", json=TEST_USER)
        
        if response.status_code == 201 or response.status_code == 200:
            data = response.json()
            global auth_token, user_id
            auth_token = data.get("access_token")
            user_data = data.get("user", {})
            user_id = user_data.get("id")
            
            if auth_token and user_id:
                print_test_result("User Registration", True, f"User created with ID: {user_id}")
                return True
            else:
                print_test_result("User Registration", False, "Missing token or user ID in response")
                return False
        else:
            print_test_result("User Registration", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("User Registration", False, f"Exception: {str(e)}")
        return False

def test_user_login():
    """Test user login endpoint"""
    print("=== Testing User Login ===")
    
    try:
        login_data = {
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        }
        response = requests.post(f"{API_BASE}/auth/login", json=login_data)
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            user_data = data.get("user", {})
            
            if token and user_data.get("email") == TEST_USER["email"]:
                global auth_token
                auth_token = token  # Update token
                print_test_result("User Login", True, f"Login successful for {user_data.get('email')}")
                return True
            else:
                print_test_result("User Login", False, "Invalid response structure")
                return False
        else:
            print_test_result("User Login", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("User Login", False, f"Exception: {str(e)}")
        return False

def test_get_current_user():
    """Test get current user endpoint"""
    print("=== Testing Get Current User ===")
    
    if not auth_token:
        print_test_result("Get Current User", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("email") == TEST_USER["email"]:
                print_test_result("Get Current User", True, f"Retrieved user: {data.get('name')}")
                return True
            else:
                print_test_result("Get Current User", False, "User data mismatch")
                return False
        else:
            print_test_result("Get Current User", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Get Current User", False, f"Exception: {str(e)}")
        return False

def test_create_lead():
    """Test create lead endpoint"""
    print("=== Testing Create Lead ===")
    
    if not auth_token:
        print_test_result("Create Lead", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.post(f"{API_BASE}/leads", json=TEST_LEAD, headers=headers)
        
        if response.status_code == 200 or response.status_code == 201:
            data = response.json()
            global created_lead_id
            created_lead_id = data.get("id")
            
            if created_lead_id and data.get("name") == TEST_LEAD["name"]:
                print_test_result("Create Lead", True, f"Lead created with ID: {created_lead_id}")
                return True
            else:
                print_test_result("Create Lead", False, "Invalid response structure")
                return False
        else:
            print_test_result("Create Lead", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Create Lead", False, f"Exception: {str(e)}")
        return False

def test_get_leads():
    """Test get leads endpoint"""
    print("=== Testing Get Leads ===")
    
    if not auth_token:
        print_test_result("Get Leads", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/leads", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                print_test_result("Get Leads", True, f"Retrieved {len(data)} leads")
                return True
            else:
                print_test_result("Get Leads", True, "No leads found (empty list)")
                return True
        else:
            print_test_result("Get Leads", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Get Leads", False, f"Exception: {str(e)}")
        return False

def test_get_single_lead():
    """Test get single lead endpoint"""
    print("=== Testing Get Single Lead ===")
    
    if not auth_token or not created_lead_id:
        print_test_result("Get Single Lead", False, "No auth token or lead ID available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/leads/{created_lead_id}", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("id") == created_lead_id:
                print_test_result("Get Single Lead", True, f"Retrieved lead: {data.get('name')}")
                return True
            else:
                print_test_result("Get Single Lead", False, "Lead ID mismatch")
                return False
        else:
            print_test_result("Get Single Lead", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Get Single Lead", False, f"Exception: {str(e)}")
        return False

def test_update_lead():
    """Test update lead endpoint"""
    print("=== Testing Update Lead ===")
    
    if not auth_token or not created_lead_id:
        print_test_result("Update Lead", False, "No auth token or lead ID available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        update_data = {"status": "Contacted", "notes": "Updated notes after initial contact"}
        response = requests.put(f"{API_BASE}/leads/{created_lead_id}", json=update_data, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "Contacted":
                print_test_result("Update Lead", True, f"Lead updated successfully")
                return True
            else:
                print_test_result("Update Lead", False, "Update not reflected in response")
                return False
        else:
            print_test_result("Update Lead", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Update Lead", False, f"Exception: {str(e)}")
        return False

def test_search_leads():
    """Test lead search functionality"""
    print("=== Testing Lead Search ===")
    
    if not auth_token:
        print_test_result("Lead Search", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/leads?search=Sarah", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print_test_result("Lead Search", True, f"Search returned {len(data)} results")
                return True
            else:
                print_test_result("Lead Search", False, "Invalid response format")
                return False
        else:
            print_test_result("Lead Search", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Lead Search", False, f"Exception: {str(e)}")
        return False

def test_create_deal():
    """Test create deal endpoint"""
    print("=== Testing Create Deal ===")
    
    if not auth_token:
        print_test_result("Create Deal", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        deal_data = TEST_DEAL.copy()
        if created_lead_id:
            deal_data["lead_id"] = created_lead_id
        
        response = requests.post(f"{API_BASE}/deals", json=deal_data, headers=headers)
        
        if response.status_code == 200 or response.status_code == 201:
            data = response.json()
            global created_deal_id
            created_deal_id = data.get("id")
            
            if created_deal_id and data.get("title") == TEST_DEAL["title"]:
                print_test_result("Create Deal", True, f"Deal created with ID: {created_deal_id}")
                return True
            else:
                print_test_result("Create Deal", False, "Invalid response structure")
                return False
        else:
            print_test_result("Create Deal", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Create Deal", False, f"Exception: {str(e)}")
        return False

def test_get_deals():
    """Test get deals endpoint"""
    print("=== Testing Get Deals ===")
    
    if not auth_token:
        print_test_result("Get Deals", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/deals", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print_test_result("Get Deals", True, f"Retrieved {len(data)} deals")
                return True
            else:
                print_test_result("Get Deals", False, "Invalid response format")
                return False
        else:
            print_test_result("Get Deals", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Get Deals", False, f"Exception: {str(e)}")
        return False

def test_update_deal():
    """Test update deal endpoint"""
    print("=== Testing Update Deal ===")
    
    if not auth_token or not created_deal_id:
        print_test_result("Update Deal", False, "No auth token or deal ID available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        update_data = {"stage": "Qualified", "value": 55000.0}
        response = requests.put(f"{API_BASE}/deals/{created_deal_id}", json=update_data, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("stage") == "Qualified" and data.get("value") == 55000.0:
                print_test_result("Update Deal", True, "Deal updated successfully")
                return True
            else:
                print_test_result("Update Deal", False, "Update not reflected in response")
                return False
        else:
            print_test_result("Update Deal", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Update Deal", False, f"Exception: {str(e)}")
        return False

def test_create_activity():
    """Test create activity endpoint"""
    print("=== Testing Create Activity ===")
    
    if not auth_token or not created_lead_id:
        print_test_result("Create Activity", False, "No auth token or lead ID available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        activity_data = TEST_ACTIVITY.copy()
        activity_data["related_id"] = created_lead_id
        
        response = requests.post(f"{API_BASE}/activities", json=activity_data, headers=headers)
        
        if response.status_code == 200 or response.status_code == 201:
            data = response.json()
            global created_activity_id
            created_activity_id = data.get("id")
            
            if created_activity_id and data.get("title") == TEST_ACTIVITY["title"]:
                print_test_result("Create Activity", True, f"Activity created with ID: {created_activity_id}")
                return True
            else:
                print_test_result("Create Activity", False, "Invalid response structure")
                return False
        else:
            print_test_result("Create Activity", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Create Activity", False, f"Exception: {str(e)}")
        return False

def test_get_activities():
    """Test get activities endpoint"""
    print("=== Testing Get Activities ===")
    
    if not auth_token:
        print_test_result("Get Activities", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/activities", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print_test_result("Get Activities", True, f"Retrieved {len(data)} activities")
                return True
            else:
                print_test_result("Get Activities", False, "Invalid response format")
                return False
        else:
            print_test_result("Get Activities", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Get Activities", False, f"Exception: {str(e)}")
        return False

def test_dashboard_stats():
    """Test dashboard stats endpoint"""
    print("=== Testing Dashboard Stats ===")
    
    if not auth_token:
        print_test_result("Dashboard Stats", False, "No auth token available")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{API_BASE}/dashboard", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            required_fields = ["total_leads", "total_deals", "total_deal_value", "active_deals", "closed_won_deals", "recent_activities"]
            
            if all(field in data for field in required_fields):
                print_test_result("Dashboard Stats", True, f"Stats: {data['total_leads']} leads, {data['total_deals']} deals, ${data['total_deal_value']} value")
                return True
            else:
                missing_fields = [field for field in required_fields if field not in data]
                print_test_result("Dashboard Stats", False, f"Missing fields: {missing_fields}")
                return False
        else:
            print_test_result("Dashboard Stats", False, f"Status: {response.status_code}, Response: {response.text}")
            return False
            
    except Exception as e:
        print_test_result("Dashboard Stats", False, f"Exception: {str(e)}")
        return False

def test_unauthorized_access():
    """Test that endpoints properly reject unauthorized requests"""
    print("=== Testing Unauthorized Access ===")
    
    try:
        # Test without token
        response = requests.get(f"{API_BASE}/leads")
        
        if response.status_code == 401 or response.status_code == 403:
            print_test_result("Unauthorized Access Protection", True, "Properly rejected unauthorized request")
            return True
        else:
            print_test_result("Unauthorized Access Protection", False, f"Expected 401/403, got {response.status_code}")
            return False
            
    except Exception as e:
        print_test_result("Unauthorized Access Protection", False, f"Exception: {str(e)}")
        return False

def test_delete_operations():
    """Test delete operations for cleanup"""
    print("=== Testing Delete Operations ===")
    
    if not auth_token:
        print_test_result("Delete Operations", False, "No auth token available")
        return False
    
    success_count = 0
    total_tests = 0
    
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Delete deal
    if created_deal_id:
        total_tests += 1
        try:
            response = requests.delete(f"{API_BASE}/deals/{created_deal_id}", headers=headers)
            if response.status_code == 200:
                success_count += 1
                print("    ✅ Deal deleted successfully")
            else:
                print(f"    ❌ Deal deletion failed: {response.status_code}")
        except Exception as e:
            print(f"    ❌ Deal deletion error: {str(e)}")
    
    # Delete lead
    if created_lead_id:
        total_tests += 1
        try:
            response = requests.delete(f"{API_BASE}/leads/{created_lead_id}", headers=headers)
            if response.status_code == 200:
                success_count += 1
                print("    ✅ Lead deleted successfully")
            else:
                print(f"    ❌ Lead deletion failed: {response.status_code}")
        except Exception as e:
            print(f"    ❌ Lead deletion error: {str(e)}")
    
    if total_tests > 0:
        print_test_result("Delete Operations", success_count == total_tests, f"{success_count}/{total_tests} deletions successful")
        return success_count == total_tests
    else:
        print_test_result("Delete Operations", True, "No items to delete")
        return True

def main():
    """Run all backend tests"""
    print("🚀 Starting Sales Management App Backend Tests")
    print("=" * 60)
    
    test_results = []
    
    # Authentication Tests
    test_results.append(("User Registration", test_user_registration()))
    test_results.append(("User Login", test_user_login()))
    test_results.append(("Get Current User", test_get_current_user()))
    
    # Lead Management Tests
    test_results.append(("Create Lead", test_create_lead()))
    test_results.append(("Get Leads", test_get_leads()))
    test_results.append(("Get Single Lead", test_get_single_lead()))
    test_results.append(("Update Lead", test_update_lead()))
    test_results.append(("Search Leads", test_search_leads()))
    
    # Deal Management Tests
    test_results.append(("Create Deal", test_create_deal()))
    test_results.append(("Get Deals", test_get_deals()))
    test_results.append(("Update Deal", test_update_deal()))
    
    # Activity Tests
    test_results.append(("Create Activity", test_create_activity()))
    test_results.append(("Get Activities", test_get_activities()))
    
    # Dashboard Tests
    test_results.append(("Dashboard Stats", test_dashboard_stats()))
    
    # Security Tests
    test_results.append(("Unauthorized Access", test_unauthorized_access()))
    
    # Cleanup Tests
    test_results.append(("Delete Operations", test_delete_operations()))
    
    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend is working correctly.")
        return True
    else:
        print(f"⚠️  {total - passed} tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)