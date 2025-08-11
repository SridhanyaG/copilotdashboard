#!/usr/bin/env python3
"""
Test script to verify GitHub GraphQL connection
"""
import asyncio
import os
from dotenv import load_dotenv
from app.graphql.client import GitHubGraphQLClient

async def test_github_connection():
    """Test the GitHub GraphQL connection"""
    load_dotenv()
    
    try:
        # Initialize the client
        client = GitHubGraphQLClient()
        
        # Test basic connection
        print("Testing GitHub GraphQL connection...")
        success = await client.test_connection()
        
        if success:
            print("✅ Successfully connected to GitHub GraphQL API!")
            
            # Test organization access
            org_name = os.getenv("GITHUB_ORG", "your-org")
            print(f"Testing organization access for: {org_name}")
            
            try:
                org_data = await client.get_organization_members(org_name)
                print(f"✅ Successfully accessed organization: {org_name}")
                print(f"   Members found: {org_data['organization']['membersWithRole']['totalCount']}")
                print(f"   Teams found: {org_data['organization']['teams']['totalCount']}")
            except Exception as e:
                print(f"❌ Failed to access organization {org_name}: {e}")
                print("   This might be due to:")
                print("   - Organization doesn't exist")
                print("   - You don't have access to the organization")
                print("   - Token doesn't have 'read:org' permission")
        else:
            print("❌ Failed to connect to GitHub GraphQL API")
            print("   Check your GITHUB_TOKEN and permissions")
            
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        print("   Make sure GITHUB_TOKEN is set in your .env file")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    asyncio.run(test_github_connection())
