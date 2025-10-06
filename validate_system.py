#!/usr/bin/env python3
"""
QuantumOS.ai System Validation Script

This script validates that all components of the QuantumOS.ai system are working correctly.
Run this script to ensure your deployment is ready for production.
"""

import requests
import json
import sys
import time
from typing import Dict, Any, Optional

class QuantumOSValidator:
    def __init__(self, backend_url: str = "http://localhost:8000"):
        self.backend_url = backend_url
        self.test_identity_id = None
        self.test_conversation_id = None
        self.results = {
            "backend_health": False,
            "identity_creation": False,
            "knowledge_storage": False,
            "knowledge_query": False,
            "conversation_creation": False,
            "task_creation": False,
            "knowledge_graph": False,
            "overall_status": False
        }
    
    def print_status(self, test_name: str, status: bool, message: str = ""):
        """Print test status with emoji indicators"""
        emoji = "✅" if status else "❌"
        print(f"{emoji} {test_name}: {message}")
        return status
    
    def test_backend_health(self) -> bool:
        """Test backend health endpoint"""
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self.print_status(
                    "Backend Health", 
                    True, 
                    f"Service: {data.get('service', 'Unknown')}"
                )
            else:
                return self.print_status("Backend Health", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Backend Health", False, f"Error: {str(e)}")
    
    def test_identity_creation(self) -> bool:
        """Test simple identity creation"""
        try:
            response = requests.post(
                f"{self.backend_url}/v1/identity/create-simple",
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                self.test_identity_id = data.get("userId")
                return self.print_status(
                    "Identity Creation", 
                    True, 
                    f"Created identity: {self.test_identity_id}"
                )
            else:
                return self.print_status("Identity Creation", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Identity Creation", False, f"Error: {str(e)}")
    
    def test_knowledge_storage(self) -> bool:
        """Test knowledge storage with embedding"""
        if not self.test_identity_id:
            return self.print_status("Knowledge Storage", False, "No identity ID available")
        
        try:
            test_knowledge = {
                "identity_id": self.test_identity_id,
                "content": "I am a software engineer specializing in AI and machine learning. I love building intelligent systems.",
                "metadata": {"category": "professional", "test": True}
            }
            
            response = requests.post(
                f"{self.backend_url}/v1/knowledge/embed",
                headers={"Content-Type": "application/json"},
                json=test_knowledge,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                return self.print_status(
                    "Knowledge Storage", 
                    True, 
                    f"Stored knowledge with ID: {data.get('id')}"
                )
            else:
                return self.print_status("Knowledge Storage", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Knowledge Storage", False, f"Error: {str(e)}")
    
    def test_knowledge_query(self) -> bool:
        """Test knowledge query functionality"""
        if not self.test_identity_id:
            return self.print_status("Knowledge Query", False, "No identity ID available")
        
        try:
            query_data = {
                "identity_id": self.test_identity_id,
                "query_text": "What are my professional skills?",
                "limit": 5,
                "threshold": 0.7
            }
            
            response = requests.post(
                f"{self.backend_url}/v1/knowledge/query",
                headers={"Content-Type": "application/json"},
                json=query_data,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                results_count = len(data.get("results", []))
                return self.print_status(
                    "Knowledge Query", 
                    True, 
                    f"Found {results_count} relevant results"
                )
            else:
                return self.print_status("Knowledge Query", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Knowledge Query", False, f"Error: {str(e)}")
    
    def test_conversation_creation(self) -> bool:
        """Test conversation creation"""
        if not self.test_identity_id:
            return self.print_status("Conversation Creation", False, "No identity ID available")
        
        try:
            conversation_data = {
                "identity_id": self.test_identity_id,
                "title": "Test Conversation"
            }
            
            response = requests.post(
                f"{self.backend_url}/v1/conversations",
                headers={"Content-Type": "application/json"},
                json=conversation_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.test_conversation_id = data.get("id")
                return self.print_status(
                    "Conversation Creation", 
                    True, 
                    f"Created conversation: {self.test_conversation_id}"
                )
            else:
                return self.print_status("Conversation Creation", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Conversation Creation", False, f"Error: {str(e)}")
    
    def test_task_creation(self) -> bool:
        """Test task creation"""
        if not self.test_identity_id:
            return self.print_status("Task Creation", False, "No identity ID available")
        
        try:
            task_data = {
                "identity_id": self.test_identity_id,
                "content": "Test task for system validation",
                "priority": "medium"
            }
            
            response = requests.post(
                f"{self.backend_url}/v1/tasks",
                headers={"Content-Type": "application/json"},
                json=task_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return self.print_status(
                    "Task Creation", 
                    True, 
                    f"Created task: {data.get('id')}"
                )
            else:
                return self.print_status("Task Creation", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Task Creation", False, f"Error: {str(e)}")
    
    def test_knowledge_graph(self) -> bool:
        """Test knowledge graph generation"""
        if not self.test_identity_id:
            return self.print_status("Knowledge Graph", False, "No identity ID available")
        
        try:
            response = requests.get(
                f"{self.backend_url}/v1/knowledge/{self.test_identity_id}/graph",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                nodes_count = len(data.get("nodes", []))
                return self.print_status(
                    "Knowledge Graph", 
                    True, 
                    f"Generated graph with {nodes_count} nodes"
                )
            else:
                return self.print_status("Knowledge Graph", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.print_status("Knowledge Graph", False, f"Error: {str(e)}")
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all validation tests"""
        print("🚀 QuantumOS.ai System Validation")
        print("=" * 50)
        
        # Run tests in order
        self.results["backend_health"] = self.test_backend_health()
        
        if self.results["backend_health"]:
            self.results["identity_creation"] = self.test_identity_creation()
            
            if self.results["identity_creation"]:
                self.results["knowledge_storage"] = self.test_knowledge_storage()
                self.results["knowledge_query"] = self.test_knowledge_query()
                self.results["conversation_creation"] = self.test_conversation_creation()
                self.results["task_creation"] = self.test_task_creation()
                self.results["knowledge_graph"] = self.test_knowledge_graph()
        
        # Calculate overall status
        passed_tests = sum(1 for result in self.results.values() if result)
        total_tests = len(self.results) - 1  # Exclude overall_status
        self.results["overall_status"] = passed_tests == total_tests
        
        # Print summary
        print("\n" + "=" * 50)
        print("📊 VALIDATION SUMMARY")
        print("=" * 50)
        
        for test_name, status in self.results.items():
            if test_name != "overall_status":
                emoji = "✅" if status else "❌"
                print(f"{emoji} {test_name.replace('_', ' ').title()}")
        
        print(f"\n🎯 Overall Status: {'✅ PASSED' if self.results['overall_status'] else '❌ FAILED'}")
        print(f"📈 Tests Passed: {passed_tests}/{total_tests}")
        
        if self.results["overall_status"]:
            print("\n🎉 Congratulations! Your QuantumOS.ai system is ready for production!")
            print("🌟 You can now deploy to Railway (backend) and Vercel (frontend)")
        else:
            print("\n⚠️  Some tests failed. Please check the errors above and fix them before deployment.")
        
        return self.results

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate QuantumOS.ai system")
    parser.add_argument(
        "--backend-url", 
        default="http://localhost:8000",
        help="Backend URL to test (default: http://localhost:8000)"
    )
    
    args = parser.parse_args()
    
    validator = QuantumOSValidator(args.backend_url)
    results = validator.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if results["overall_status"] else 1)

if __name__ == "__main__":
    main()
