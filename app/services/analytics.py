import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import re
from app.graphql.client import GitHubGraphQLClient

logger = logging.getLogger(__name__)

class AnalyticsService:
    def __init__(self, github_client: GitHubGraphQLClient):
        self.github_client = github_client
    
    async def get_usage_stats(
        self, 
        user_id: Optional[str] = None, 
        repository_id: Optional[str] = None, 
        days: int = 30,
        team_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get overall usage statistics"""
        try:
            stats = {
                "total_commits": 0,
                "total_additions": 0,
                "total_deletions": 0,
                "total_files_changed": 0,
                "copilot_related_commits": 0,
                "copilot_related_additions": 0,
                "copilot_related_deletions": 0,
                "language_breakdown": {},
                "daily_activity": {},
                "user_activity": {},
                "repository_activity": {}
            }
            
            # Get data based on filters
            if user_id:
                user_data = await self.github_client.get_user_activity(user_id, days)
                stats.update(self._process_user_activity(user_data))
            elif repository_id:
                owner, repo = repository_id.split('/')
                repo_data = await self.github_client.get_repository_activity(owner, repo, days)
                stats.update(self._process_repository_activity(repo_data))
            else:
                # Get user data (personal account)
                import os
                username = os.getenv("GITHUB_ORG", "SridhanyaG")
                try:
                    user_data = await self.github_client.get_user_activity(username, days)
                    stats.update(self._process_user_activity(user_data))
                except Exception as e:
                    logger.error(f"Could not get user data for {username}: {e}")
                    raise
            
            return stats
        except Exception as e:
            logger.error(f"Error getting usage stats: {e}")
            raise
    
    async def get_user_analytics(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Get user-specific analytics"""
        try:
            user_data = await self.github_client.get_user_activity(user_id, days)
            
            analytics = {
                "user": user_data.get("user", {}),
                "activity_summary": self._process_user_activity(user_data),
                "repositories": [],
                "copilot_usage": self._analyze_copilot_usage(user_data),
                "productivity_metrics": self._calculate_productivity_metrics(user_data),
                "language_preferences": self._analyze_language_preferences(user_data)
            }
            
            # Get repository details
            if user_data.get("user", {}).get("repositories"):
                for repo in user_data["user"]["repositories"]["nodes"]:
                    repo_analytics = await self._get_repository_analytics_for_user(
                        user_id, repo["name"], days
                    )
                    analytics["repositories"].append(repo_analytics)
            
            return analytics
        except Exception as e:
            logger.error(f"Error getting user analytics: {e}")
            raise
    
    async def get_repository_analytics(self, repository_id: str, days: int = 30) -> Dict[str, Any]:
        """Get repository-specific analytics"""
        try:
            owner, repo = repository_id.split('/')
            repo_data = await self.github_client.get_repository_activity(owner, repo, days)
            
            analytics = {
                "repository": repo_data.get("repository", {}),
                "activity_summary": self._process_repository_activity(repo_data),
                "copilot_usage": self._analyze_copilot_usage(repo_data),
                "contributor_activity": self._analyze_contributor_activity(repo_data),
                "language_breakdown": self._analyze_language_breakdown(repo_data),
                "commit_trends": self._analyze_commit_trends(repo_data)
            }
            
            return analytics
        except Exception as e:
            logger.error(f"Error getting repository analytics: {e}")
            raise
    
    async def get_line_edit_stats(
        self, 
        user_id: Optional[str] = None, 
        repository_id: Optional[str] = None, 
        days: int = 30
    ) -> Dict[str, Any]:
        """Get line edit statistics"""
        try:
            if user_id:
                user_data = await self.github_client.get_user_activity(user_id, days)
                return self._analyze_line_edits(user_data)
            elif repository_id:
                owner, repo = repository_id.split('/')
                repo_data = await self.github_client.get_repository_activity(owner, repo, days)
                return self._analyze_line_edits(repo_data)
            else:
                return {"error": "Either user_id or repository_id must be provided"}
        except Exception as e:
            logger.error(f"Error getting line edit stats: {e}")
            raise
    
    async def get_tab_acceptance_stats(
        self, 
        user_id: Optional[str] = None, 
        repository_id: Optional[str] = None, 
        days: int = 30
    ) -> Dict[str, Any]:
        """Get tab acceptance statistics"""
        try:
            # Search for commits that might indicate Copilot usage
            search_terms = [
                "copilot",
                "ai-generated",
                "auto-generated",
                "suggestion",
                "completion"
            ]
            
            acceptance_stats = {
                "total_suggestions": 0,
                "accepted_suggestions": 0,
                "rejected_suggestions": 0,
                "acceptance_rate": 0.0,
                "daily_acceptance": {},
                "language_acceptance": {},
                "file_type_acceptance": {}
            }
            
            for term in search_terms:
                search_results = await self.github_client.search_copilot_commits(term, days)
                acceptance_stats.update(self._analyze_acceptance_patterns(search_results))
            
            return acceptance_stats
        except Exception as e:
            logger.error(f"Error getting tab acceptance stats: {e}")
            raise
    
    async def get_language_stats(
        self, 
        user_id: Optional[str] = None, 
        repository_id: Optional[str] = None, 
        days: int = 30
    ) -> Dict[str, Any]:
        """Get language-specific statistics"""
        try:
            if user_id:
                user_data = await self.github_client.get_user_activity(user_id, days)
                return self._analyze_language_preferences(user_data)
            elif repository_id:
                owner, repo = repository_id.split('/')
                repo_data = await self.github_client.get_repository_activity(owner, repo, days)
                return self._analyze_language_breakdown(repo_data)
            else:
                return {"error": "Either user_id or repository_id must be provided"}
        except Exception as e:
            logger.error(f"Error getting language stats: {e}")
            raise
    
    def _process_user_activity(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process user activity data"""
        user = user_data.get("user", {})
        contributions = user.get("contributionsCollection", {})
        repositories = user.get("repositories", {}).get("nodes", [])
        
        total_commits = contributions.get("totalCommitContributions", 0)
        total_additions = 0
        total_deletions = 0
        total_files_changed = 0
        
        for repo in repositories:
            if repo.get("defaultBranchRef", {}).get("target", {}).get("history"):
                commits = repo["defaultBranchRef"]["target"]["history"]["nodes"]
                for commit in commits:
                    total_additions += commit.get("additions", 0)
                    total_deletions += commit.get("deletions", 0)
                    total_files_changed += commit.get("changedFiles", 0)
        
        return {
            "total_commits": total_commits,
            "total_additions": total_additions,
            "total_deletions": total_deletions,
            "total_files_changed": total_files_changed,
            "net_lines": total_additions - total_deletions
        }
    
    def _process_repository_activity(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process repository activity data"""
        repo = repo_data.get("repository", {})
        history = repo.get("defaultBranchRef", {}).get("target", {}).get("history", {})
        commits = history.get("nodes", [])
        
        total_commits = history.get("totalCount", 0)
        total_additions = sum(commit.get("additions", 0) for commit in commits)
        total_deletions = sum(commit.get("deletions", 0) for commit in commits)
        total_files_changed = sum(commit.get("changedFiles", 0) for commit in commits)
        
        return {
            "total_commits": total_commits,
            "total_additions": total_additions,
            "total_deletions": total_deletions,
            "total_files_changed": total_files_changed,
            "net_lines": total_additions - total_deletions
        }
    
    def _analyze_copilot_usage(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze potential Copilot usage patterns"""
        copilot_indicators = {
            "copilot_mentions": 0,
            "ai_generated_commits": 0,
            "suggestion_acceptance": 0,
            "auto_completion_usage": 0
        }
        
        # Search for Copilot-related patterns in commit messages
        if "user" in data:
            repositories = data["user"].get("repositories", {}).get("nodes", [])
        else:
            repositories = [data.get("repository", {})]
        
        for repo in repositories:
            if repo.get("defaultBranchRef", {}).get("target", {}).get("history"):
                commits = repo["defaultBranchRef"]["target"]["history"]["nodes"]
                for commit in commits:
                    message = commit.get("message", "").lower()
                    
                    # Look for Copilot-related patterns
                    if "copilot" in message:
                        copilot_indicators["copilot_mentions"] += 1
                    if any(term in message for term in ["ai-generated", "auto-generated", "suggestion"]):
                        copilot_indicators["ai_generated_commits"] += 1
                    if any(term in message for term in ["accept", "reject", "suggestion"]):
                        copilot_indicators["suggestion_acceptance"] += 1
        
        return copilot_indicators
    
    def _calculate_productivity_metrics(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate productivity metrics"""
        user = user_data.get("user", {})
        contributions = user.get("contributionsCollection", {})
        
        return {
            "commits_per_day": contributions.get("totalCommitContributions", 0) / 30,
            "pull_request_reviews": contributions.get("totalPullRequestReviewContributions", 0),
            "issues_created": contributions.get("totalIssueContributions", 0),
            "repositories_contributed": len(user.get("repositories", {}).get("nodes", []))
        }
    
    def _analyze_language_preferences(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze language preferences"""
        user = user_data.get("user", {})
        repositories = user.get("repositories", {}).get("nodes", [])
        
        language_stats = {}
        for repo in repositories:
            language = repo.get("primaryLanguage", {}).get("name", "Unknown")
            if language in language_stats:
                language_stats[language]["count"] += 1
            else:
                language_stats[language] = {"count": 1, "color": repo.get("primaryLanguage", {}).get("color", "#000000")}
        
        return language_stats
    
    def _analyze_contributor_activity(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze contributor activity in repository"""
        repo = repo_data.get("repository", {})
        history = repo.get("defaultBranchRef", {}).get("target", {}).get("history", {})
        commits = history.get("nodes", [])
        
        contributors = {}
        for commit in commits:
            author = commit.get("author", {}).get("user", {})
            login = author.get("login", "Unknown")
            
            if login in contributors:
                contributors[login]["commits"] += 1
                contributors[login]["additions"] += commit.get("additions", 0)
                contributors[login]["deletions"] += commit.get("deletions", 0)
            else:
                contributors[login] = {
                    "commits": 1,
                    "additions": commit.get("additions", 0),
                    "deletions": commit.get("deletions", 0),
                    "name": author.get("name", login)
                }
        
        return contributors
    
    def _analyze_language_breakdown(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze language breakdown in repository"""
        repo = repo_data.get("repository", {})
        languages = repo.get("languages", {}).get("nodes", [])
        
        language_stats = {}
        total_size = repo.get("languages", {}).get("totalSize", 0)
        
        for language in languages:
            name = language.get("name", "Unknown")
            size = language.get("size", 0)
            percentage = (size / total_size * 100) if total_size > 0 else 0
            
            language_stats[name] = {
                "size": size,
                "percentage": percentage,
                "color": language.get("color", "#000000")
            }
        
        return language_stats
    
    def _analyze_commit_trends(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze commit trends over time"""
        repo = repo_data.get("repository", {})
        history = repo.get("defaultBranchRef", {}).get("target", {}).get("history", {})
        commits = history.get("nodes", [])
        
        daily_commits = {}
        for commit in commits:
            date = commit.get("committedDate", "")[:10]  # Get date part only
            if date in daily_commits:
                daily_commits[date]["commits"] += 1
                daily_commits[date]["additions"] += commit.get("additions", 0)
                daily_commits[date]["deletions"] += commit.get("deletions", 0)
            else:
                daily_commits[date] = {
                    "commits": 1,
                    "additions": commit.get("additions", 0),
                    "deletions": commit.get("deletions", 0)
                }
        
        return daily_commits
    
    def _analyze_line_edits(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze line edit patterns"""
        if "user" in data:
            repositories = data["user"].get("repositories", {}).get("nodes", [])
        else:
            repositories = [data.get("repository", {})]
        
        line_edit_stats = {
            "total_lines_added": 0,
            "total_lines_deleted": 0,
            "total_files_changed": 0,
            "average_lines_per_commit": 0,
            "largest_single_edit": 0,
            "edit_frequency": {}
        }
        
        total_commits = 0
        for repo in repositories:
            if repo.get("defaultBranchRef", {}).get("target", {}).get("history"):
                commits = repo["defaultBranchRef"]["target"]["history"]["nodes"]
                for commit in commits:
                    additions = commit.get("additions", 0)
                    deletions = commit.get("deletions", 0)
                    files_changed = commit.get("changedFiles", 0)
                    
                    line_edit_stats["total_lines_added"] += additions
                    line_edit_stats["total_lines_deleted"] += deletions
                    line_edit_stats["total_files_changed"] += files_changed
                    line_edit_stats["largest_single_edit"] = max(
                        line_edit_stats["largest_single_edit"], 
                        additions + deletions
                    )
                    total_commits += 1
        
        if total_commits > 0:
            line_edit_stats["average_lines_per_commit"] = (
                line_edit_stats["total_lines_added"] + line_edit_stats["total_lines_deleted"]
            ) / total_commits
        
        return line_edit_stats
    
    def _analyze_acceptance_patterns(self, search_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze acceptance patterns from search results"""
        nodes = search_results.get("search", {}).get("nodes", [])
        
        acceptance_stats = {
            "total_suggestions": len(nodes),
            "accepted_suggestions": 0,
            "rejected_suggestions": 0,
            "acceptance_rate": 0.0
        }
        
        for commit in nodes:
            message = commit.get("message", "").lower()
            if any(term in message for term in ["accept", "approved", "use"]):
                acceptance_stats["accepted_suggestions"] += 1
            elif any(term in message for term in ["reject", "decline", "ignore"]):
                acceptance_stats["rejected_suggestions"] += 1
        
        if acceptance_stats["total_suggestions"] > 0:
            acceptance_stats["acceptance_rate"] = (
                acceptance_stats["accepted_suggestions"] / acceptance_stats["total_suggestions"]
            ) * 100
        
        return acceptance_stats
    
    async def _get_repository_analytics_for_user(
        self, user_id: str, repo_name: str, days: int
    ) -> Dict[str, Any]:
        """Get repository analytics for a specific user"""
        try:
            repo_data = await self.github_client.get_repository_activity(user_id, repo_name, days)
            return {
                "name": repo_name,
                "activity": self._process_repository_activity(repo_data),
                "languages": self._analyze_language_breakdown(repo_data)
            }
        except Exception as e:
            logger.error(f"Error getting repository analytics for user {user_id}, repo {repo_name}: {e}")
            return {"name": repo_name, "error": str(e)}
    
    def _process_organization_activity(self, org_data: Dict[str, Any], days: int) -> Dict[str, Any]:
        """Process organization-wide activity"""
        org = org_data.get("organization", {})
        members = org.get("membersWithRole", {}).get("nodes", [])
        teams = org.get("teams", {}).get("nodes", [])
        
        return {
            "total_members": org.get("membersWithRole", {}).get("totalCount", 0),
            "total_teams": org.get("teams", {}).get("totalCount", 0),
            "active_members": len([m for m in members if m.get("createdAt")]),
            "team_breakdown": {team["name"]: team["members"]["totalCount"] for team in teams}
        }
