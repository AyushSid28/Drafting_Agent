#!/usr/bin/env python3
"""
Redis Connection Test Script

This script tests Redis connection by:
1. Loading environment variables from .env file
2. Attempting to connect to Redis with the configured settings
3. Performing basic Redis operations to verify functionality
4. Providing detailed status and troubleshooting information
"""

import os
import sys
import redis
import json
from typing import Dict, Any, Optional
from datetime import datetime

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Successfully loaded .env file")
except ImportError:
    print("⚠️  python-dotenv not found. Using environment variables directly.")
except Exception as e:
    print(f"⚠️  Error loading .env file: {e}")

class RedisConnectionTester:
    def __init__(self):
        self.host = os.getenv('REDIS_HOST', 'localhost')
        self.port = int(os.getenv('REDIS_PORT', '6379'))
        self.db = int(os.getenv('REDIS_DB', '0'))
        self.password = os.getenv('REDIS_PASSWORD')
        self.client = None
        self.connection_status = {
            'connected': False,
            'error': None,
            'details': {}
        }

    def print_configuration(self):
        """Print current Redis configuration"""
        print("\n" + "="*60)
        print("🔧 REDIS CONFIGURATION")
        print("="*60)
        print(f"Host: {self.host}")
        print(f"Port: {self.port}")
        print(f"Database: {self.db}")
        print(f"Password: {'Set' if self.password else 'Not set'}")
        print(f"Environment Variables:")
        print(f"  REDIS_HOST: {os.getenv('REDIS_HOST', 'Not set')}")
        print(f"  REDIS_PORT: {os.getenv('REDIS_PORT', 'Not set')}")
        print(f"  REDIS_DB: {os.getenv('REDIS_DB', 'Not set')}")
        print(f"  REDIS_PASSWORD: {'Set' if os.getenv('REDIS_PASSWORD') else 'Not set'}")

    def test_connection(self) -> bool:
        """Test basic Redis connection"""
        print("\n" + "="*60)
        print("🔗 TESTING REDIS CONNECTION")
        print("="*60)
        
        try:
            # Create Redis client
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True,
                socket_connect_timeout=10,
                socket_timeout=10
            )
            
            # Test connection with PING
            response = self.client.ping()
            if response:
                print("✅ Redis connection successful!")
                print(f"   PING response: {response}")
                self.connection_status['connected'] = True
                return True
            else:
                print("❌ Redis PING failed")
                self.connection_status['error'] = "PING failed"
                return False
                
        except redis.AuthenticationError as e:
            print(f"❌ Redis authentication failed")
            print(f"   Error: {e}")
            print(f"   Please check your Redis password")
            self.connection_status['error'] = f"Authentication failed: {e}"
            return False
            
        except redis.ConnectionError as e:
            print(f"❌ Redis connection failed")
            print(f"   Error: {e}")
            print(f"   Please ensure Redis is running on {self.host}:{self.port}")
            self.connection_status['error'] = f"Connection failed: {e}"
            return False
            
        except Exception as e:
            print(f"❌ Unexpected error connecting to Redis")
            print(f"   Error: {e}")
            self.connection_status['error'] = f"Unexpected error: {e}"
            return False

    def test_basic_operations(self) -> bool:
        """Test basic Redis operations"""
        if not self.client:
            print("❌ Cannot test operations - no Redis client available")
            return False
            
        print("\n" + "="*60)
        print("🧪 TESTING BASIC REDIS OPERATIONS")
        print("="*60)
        
        test_key = "redis_test_connection"
        test_data = {
            "timestamp": datetime.now().isoformat(),
            "test": True,
            "message": "Redis connection test successful"
        }
        
        try:
            # Test SET operation
            print("Testing SET operation...")
            result = self.client.set(test_key, json.dumps(test_data))
            if result:
                print("✅ SET operation successful")
            else:
                print("❌ SET operation failed")
                return False
            
            # Test GET operation
            print("Testing GET operation...")
            retrieved_data = self.client.get(test_key)
            if retrieved_data:
                parsed_data = json.loads(retrieved_data)
                print("✅ GET operation successful")
                print(f"   Retrieved data: {parsed_data}")
            else:
                print("❌ GET operation failed")
                return False
            
            # Test EXISTS operation
            print("Testing EXISTS operation...")
            exists = self.client.exists(test_key)
            if exists:
                print("✅ EXISTS operation successful")
            else:
                print("❌ EXISTS operation failed")
                return False
            
            # Test TTL operation
            print("Testing TTL operation...")
            ttl = self.client.ttl(test_key)
            print(f"✅ TTL operation successful (TTL: {ttl})")
            
            # Test DELETE operation
            print("Testing DELETE operation...")
            deleted = self.client.delete(test_key)
            if deleted:
                print("✅ DELETE operation successful")
            else:
                print("❌ DELETE operation failed")
                return False
            
            print("\n✅ All basic Redis operations successful!")
            return True
            
        except Exception as e:
            print(f"❌ Error during Redis operations: {e}")
            return False

    def get_server_info(self) -> Dict[str, Any]:
        """Get Redis server information"""
        if not self.client:
            return {}
            
        try:
            info = self.client.info()
            return {
                'redis_version': info.get('redis_version', 'Unknown'),
                'connected_clients': info.get('connected_clients', 0),
                'used_memory_human': info.get('used_memory_human', 'Unknown'),
                'total_commands_processed': info.get('total_commands_processed', 0),
                'uptime_in_seconds': info.get('uptime_in_seconds', 0)
            }
        except Exception as e:
            return {'error': str(e)}

    def print_server_info(self):
        """Print Redis server information"""
        print("\n" + "="*60)
        print("📊 REDIS SERVER INFORMATION")
        print("="*60)
        
        if not self.client:
            print("❌ Cannot get server info - no Redis client available")
            return
            
        try:
            info = self.get_server_info()
            if 'error' in info:
                print(f"❌ Error getting server info: {info['error']}")
                return
                
            print(f"Redis Version: {info.get('redis_version', 'Unknown')}")
            print(f"Connected Clients: {info.get('connected_clients', 0)}")
            print(f"Used Memory: {info.get('used_memory_human', 'Unknown')}")
            print(f"Total Commands Processed: {info.get('total_commands_processed', 0)}")
            print(f"Uptime: {info.get('uptime_in_seconds', 0)} seconds")
            
        except Exception as e:
            print(f"❌ Error getting server information: {e}")

    def print_troubleshooting_tips(self):
        """Print troubleshooting tips"""
        print("\n" + "="*60)
        print("🔧 TROUBLESHOOTING TIPS")
        print("="*60)
        
        if not self.connection_status['connected']:
            print("If Redis connection failed, try the following:")
            print()
            print("1. Start Redis locally with Docker:")
            print("   docker run -d --name redis-session -p 6379:6379 redis/redis-stack:latest")
            print()
            print("2. Check if Redis is running:")
            print("   docker ps | grep redis")
            print()
            print("3. Test Redis connection manually:")
            print("   redis-cli ping")
            print()
            print("4. Check your .env file configuration:")
            print("   REDIS_HOST=localhost")
            print("   REDIS_PORT=6379")
            print("   REDIS_DB=0")
            print("   REDIS_PASSWORD=your_password_if_required")
            print()
            print("5. If using remote Redis, ensure:")
            print("   - Firewall allows connections to Redis port")
            print("   - Redis is configured to accept remote connections")
            print("   - Authentication credentials are correct")
        else:
            print("✅ Redis connection is working properly!")
            print("No troubleshooting needed.")

    def run_comprehensive_test(self):
        """Run comprehensive Redis connection test"""
        print("🚀 Starting Redis Connection Test")
        print(f"Timestamp: {datetime.now().isoformat()}")
        
        # Print configuration
        self.print_configuration()
        
        # Test connection
        connection_success = self.test_connection()
        
        if connection_success:
            # Test basic operations
            operations_success = self.test_basic_operations()
            
            # Print server information
            self.print_server_info()
            
            # Summary
            print("\n" + "="*60)
            print("📋 TEST SUMMARY")
            print("="*60)
            print(f"Connection: {'✅ SUCCESS' if connection_success else '❌ FAILED'}")
            print(f"Operations: {'✅ SUCCESS' if operations_success else '❌ FAILED'}")
            
            if connection_success and operations_success:
                print("\n🎉 Redis connection test completed successfully!")
                print("Redis is ready for use.")
            else:
                print("\n⚠️  Redis connection test completed with issues.")
        else:
            print("\n" + "="*60)
            print("📋 TEST SUMMARY")
            print("="*60)
            print("❌ Redis connection failed")
        
        # Print troubleshooting tips
        self.print_troubleshooting_tips()

def main():
    """Main function to run the Redis connection test"""
    tester = RedisConnectionTester()
    tester.run_comprehensive_test()

if __name__ == "__main__":
    main() 