import os
import logging
from typing import Dict, Any, Optional
from gql import gql, Client
from gql.transport.aiohttp import AIOHTTPTransport
import aiohttp
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class GitHubGraphQLClient:
    def __init__(self):
        self.github_url = os.getenv("GITHUB_ENTERPRISE_URL", "https://api.github.com")
        self.token = os.getenv("GITHUB_TOKEN")
        
        if not self.token:
            raise ValueError("GITHUB_TOKEN environment variable is required")
        
        # Set up GraphQL transport
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        
        transport = AIOHTTPTransport(
            url=f"{self.github_url}/graphql",
            headers=headers
        )
        
        self.client = Client(
            transport=transport,
            fetch_schema_from_transport=True,
        )
    
    async def test_connection(self) -> bool:
        """Test the connection to GitHub GraphQL API"""
        try:
            query = gql("""
                query {
                    viewer {
                        login
                        name
                    }
                }
            """)
            
            result = await self.client.execute_async(query)
            logger.info(f"Connected to GitHub as: {result['viewer']['login']}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to GitHub GraphQL API: {e}")
            return False
    
    async def execute_query(self, query_string: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a GraphQL query"""
        try:
            if isinstance(query_string, str):
                query = gql(query_string)
            else:
                query = query_string
            result = await self.client.execute_async(query, variable_values=variables)
            return result
        except Exception as e:
            logger.error(f"Error executing GraphQL query: {e}")
            raise
    
    async def get_user_activity(self, username: str, days: int = 30) -> Dict[str, Any]:
        """Get user activity including Copilot usage"""
        query = gql("""
            query GetUserActivity($username: String!, $sinceDateTime: DateTime!, $sinceGitTimestamp: GitTimestamp!) {
                user(login: $username) {
                    login
                    name
                    contributionsCollection(from: $sinceDateTime) {
                        totalCommitContributions
                        totalPullRequestReviewContributions
                        totalIssueContributions
                    }
                    repositories(first: 100, orderBy: {field: UPDATED_AT, direction: DESC}) {
                        nodes {
                            name
                            url
                            primaryLanguage {
                                name
                            }
                            defaultBranchRef {
                                target {
                                    ... on Commit {
                                        history(since: $sinceGitTimestamp) {
                                            totalCount
                                            nodes {
                                                additions
                                                deletions
                                                changedFiles
                                                message
                                                committedDate
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        """)
        
        from datetime import datetime, timedelta
        since = datetime.now() - timedelta(days=days)
        
        variables = {
            "username": username,
            "sinceDateTime": since.isoformat(),
            "sinceGitTimestamp": since.isoformat()
        }
        
        return await self.client.execute_async(query, variable_values=variables)
    
    async def get_repository_activity(self, owner: str, name: str, days: int = 30) -> Dict[str, Any]:
        """Get repository activity including Copilot-related commits"""
        query = gql("""
            query GetRepositoryActivity($owner: String!, $name: String!, $since: GitTimestamp!) {
                repository(owner: $owner, name: $name) {
                    name
                    url
                    primaryLanguage {
                        name
                    }
                    defaultBranchRef {
                        target {
                            ... on Commit {
                                history(since: $since) {
                                    totalCount
                                    nodes {
                                        additions
                                        deletions
                                        changedFiles
                                        message
                                        committedDate
                                        author {
                                            user {
                                                login
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    languages(first: 10) {
                        nodes {
                            name
                            color
                        }
                        totalSize
                    }
                }
            }
        """)
        
        from datetime import datetime, timedelta
        since = datetime.now() - timedelta(days=days)
        
        variables = {
            "owner": owner,
            "name": name,
            "since": since.isoformat()
        }
        
        return await self.client.execute_async(query, variable_values=variables)
    
    async def get_organization_members(self, org_name: str) -> Dict[str, Any]:
        """Get organization members"""
        query = gql("""
            query GetOrganizationMembers($org: String!) {
                organization(login: $org) {
                    login
                    name
                    membersWithRole(first: 100) {
                        nodes {
                            login
                            name
                            email
                            avatarUrl
                            createdAt
                        }
                        totalCount
                    }
                    teams(first: 100) {
                        nodes {
                            name
                            description
                            members(first: 100) {
                                nodes {
                                    login
                                    name
                                }
                                totalCount
                            }
                        }
                        totalCount
                    }
                }
            }
        """)
        
        variables = {"org": org_name}
        return await self.client.execute_async(query, variable_values=variables)
    
    async def get_commit_details(self, owner: str, repo: str, commit_sha: str) -> Dict[str, Any]:
        """Get detailed commit information including file changes"""
        query = gql("""
            query GetCommitDetails($owner: String!, $repo: String!, $sha: GitObjectID!) {
                repository(owner: $owner, name: $repo) {
                    object(oid: $sha) {
                        ... on Commit {
                            message
                            additions
                            deletions
                            changedFiles
                            committedDate
                            author {
                                user {
                                    login
                                }
                            }
                            parents(first: 1) {
                                nodes {
                                    oid
                                }
                            }
                        }
                    }
                }
            }
        """)
        
        variables = {
            "owner": owner,
            "repo": repo,
            "sha": commit_sha
        }
        
        return await self.client.execute_async(query, variable_values=variables)
    
    async def search_copilot_commits(self, query: str, days: int = 30) -> Dict[str, Any]:
        """Search for commits that might be related to Copilot usage"""
        from datetime import datetime, timedelta
        since = datetime.now() - timedelta(days=days)
        
        search_query = f'{query} created:>={since.strftime("%Y-%m-%d")}'
        
        query_gql = gql("""
            query SearchCommits($query: String!) {
                search(query: $query, type: COMMIT, first: 100) {
                    nodes {
                        ... on Commit {
                            message
                            additions
                            deletions
                            changedFiles
                            committedDate
                            repository {
                                name
                                owner {
                                    login
                                }
                            }
                            author {
                                user {
                                    login
                                }
                            }
                        }
                    }
                    repositoryCount
                    commitCount
                }
            }
        """)
        
        variables = {"query": search_query}
        return await self.client.execute_async(query_gql, variable_values=variables)
    
    async def get_user_repositories(self, username: str) -> Dict[str, Any]:
        """Get user's repositories"""
        query = gql("""
            query GetUserRepositories($username: String!) {
                user(login: $username) {
                    login
                    repositories(first: 100, orderBy: {field: UPDATED_AT, direction: DESC}) {
                        nodes {
                            name
                            url
                            description
                            primaryLanguage {
                                name
                                color
                            }
                            stargazerCount
                            forkCount
                            updatedAt
                            isPrivate
                        }
                        totalCount
                    }
                }
            }
        """)
        
        variables = {"username": username}
        return await self.client.execute_async(query, variable_values=variables)
    
    async def get_enterprise_organizations(self) -> Dict[str, Any]:
        """Get enterprise organizations (Enterprise only)"""
        query = gql("""
            query GetEnterpriseOrganizations {
                enterprise(slug: "your-enterprise") {
                    organizations(first: 100) {
                        nodes {
                            login
                            name
                            description
                            membersWithRole(first: 100) {
                                totalCount
                            }
                            repositories(first: 100) {
                                totalCount
                            }
                        }
                        totalCount
                    }
                }
            }
        """)
        
        return await self.client.execute_async(query)
