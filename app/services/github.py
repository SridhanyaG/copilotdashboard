import logging
from typing import Dict, Any, List
from app.graphql.client import GitHubGraphQLClient

logger = logging.getLogger(__name__)

class GitHubService:
    def __init__(self, github_client: GitHubGraphQLClient):
        self.github_client = github_client
    
    async def get_users(self) -> List[Dict[str, Any]]:
        """Get all users from the organization"""
        try:
            # This would typically get users from your organization
            # For now, we'll return a placeholder
            return [
                {
                    "login": "user1",
                    "name": "User One",
                    "email": "user1@company.com",
                    "avatar_url": "https://github.com/user1.png",
                    "created_at": "2023-01-01T00:00:00Z"
                },
                {
                    "login": "user2", 
                    "name": "User Two",
                    "email": "user2@company.com",
                    "avatar_url": "https://github.com/user2.png",
                    "created_at": "2023-01-02T00:00:00Z"
                }
            ]
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return []
    
    async def get_repositories(self) -> List[Dict[str, Any]]:
        """Get all repositories"""
        try:
            # This would typically get repositories from your organization
            # For now, we'll return a placeholder
            return [
                {
                    "name": "repo1",
                    "full_name": "org/repo1",
                    "description": "First repository",
                    "language": "Python",
                    "stargazer_count": 10,
                    "fork_count": 5,
                    "updated_at": "2023-12-01T00:00:00Z",
                    "is_private": False
                },
                {
                    "name": "repo2",
                    "full_name": "org/repo2", 
                    "description": "Second repository",
                    "language": "JavaScript",
                    "stargazer_count": 15,
                    "fork_count": 3,
                    "updated_at": "2023-12-02T00:00:00Z",
                    "is_private": True
                }
            ]
        except Exception as e:
            logger.error(f"Error getting repositories: {e}")
            return []
    
    async def get_teams(self) -> List[Dict[str, Any]]:
        """Get all teams"""
        try:
            # This would typically get teams from your organization
            # For now, we'll return a placeholder
            return [
                {
                    "name": "Frontend Team",
                    "description": "Frontend development team",
                    "member_count": 5
                },
                {
                    "name": "Backend Team",
                    "description": "Backend development team", 
                    "member_count": 8
                },
                {
                    "name": "DevOps Team",
                    "description": "DevOps and infrastructure team",
                    "member_count": 3
                }
            ]
        except Exception as e:
            logger.error(f"Error getting teams: {e}")
            return []
    
    async def get_user_repositories(self, username: str) -> List[Dict[str, Any]]:
        """Get repositories for a specific user"""
        try:
            user_data = await self.github_client.get_user_repositories(username)
            repositories = user_data.get("user", {}).get("repositories", {}).get("nodes", [])
            return repositories
        except Exception as e:
            logger.error(f"Error getting user repositories: {e}")
            return []
    
    async def get_organization_members(self, org_name: str) -> List[Dict[str, Any]]:
        """Get organization members"""
        try:
            org_data = await self.github_client.get_organization_members(org_name)
            members = org_data.get("organization", {}).get("membersWithRole", {}).get("nodes", [])
            return members
        except Exception as e:
            logger.error(f"Error getting organization members: {e}")
            return []
    
    async def search_repositories(self, query: str) -> List[Dict[str, Any]]:
        """Search repositories"""
        try:
            # This would use GitHub's search API
            # For now, we'll return a placeholder
            return [
                {
                    "name": "search-result-1",
                    "full_name": "org/search-result-1",
                    "description": "Search result 1",
                    "language": "Python",
                    "stargazer_count": 5,
                    "fork_count": 2
                }
            ]
        except Exception as e:
            logger.error(f"Error searching repositories: {e}")
            return []
    
    async def get_repository_stats(self, owner: str, repo: str) -> Dict[str, Any]:
        """Get detailed repository statistics"""
        try:
            repo_data = await self.github_client.get_repository_activity(owner, repo)
            return {
                "name": repo,
                "owner": owner,
                "activity": repo_data.get("repository", {}),
                "languages": repo_data.get("repository", {}).get("languages", {}).get("nodes", []),
                "commits": repo_data.get("repository", {}).get("defaultBranchRef", {}).get("target", {}).get("history", {}).get("totalCount", 0)
            }
        except Exception as e:
            logger.error(f"Error getting repository stats: {e}")
            return {}
    
    async def get_user_activity_summary(self, username: str, days: int = 30) -> Dict[str, Any]:
        """Get user activity summary"""
        try:
            user_data = await self.github_client.get_user_activity(username, days)
            user = user_data.get("user", {})
            contributions = user.get("contributionsCollection", {})
            
            return {
                "username": username,
                "name": user.get("name", username),
                "commits": contributions.get("totalCommitContributions", 0),
                "pull_request_reviews": contributions.get("totalPullRequestReviewContributions", 0),
                "issues": contributions.get("totalIssueContributions", 0),
                "repositories": len(user.get("repositories", {}).get("nodes", []))
            }
        except Exception as e:
            logger.error(f"Error getting user activity summary: {e}")
            return {}
    
    async def get_enterprise_organizations(self) -> List[Dict[str, Any]]:
        """Get enterprise organizations (Enterprise only)"""
        try:
            org_data = await self.github_client.get_enterprise_organizations()
            organizations = org_data.get("enterprise", {}).get("organizations", {}).get("nodes", [])
            return organizations
        except Exception as e:
            logger.error(f"Error getting enterprise organizations: {e}")
            return []
