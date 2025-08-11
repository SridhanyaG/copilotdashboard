from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class UsageStats(BaseModel):
    """Usage statistics model"""
    total_commits: int = 0
    total_additions: int = 0
    total_deletions: int = 0
    total_files_changed: int = 0
    copilot_related_commits: int = 0
    copilot_related_additions: int = 0
    copilot_related_deletions: int = 0
    language_breakdown: Dict[str, Any] = {}
    daily_activity: Dict[str, Any] = {}
    user_activity: Dict[str, Any] = {}
    repository_activity: Dict[str, Any] = {}

class UserAnalytics(BaseModel):
    """User analytics model"""
    user: Dict[str, Any] = {}
    activity_summary: Dict[str, Any] = {}
    repositories: List[Dict[str, Any]] = []
    copilot_usage: Dict[str, Any] = {}
    productivity_metrics: Dict[str, Any] = {}
    language_preferences: Dict[str, Any] = {}

class RepositoryAnalytics(BaseModel):
    """Repository analytics model"""
    repository: Dict[str, Any] = {}
    activity_summary: Dict[str, Any] = {}
    copilot_usage: Dict[str, Any] = {}
    contributor_activity: Dict[str, Any] = {}
    language_breakdown: Dict[str, Any] = {}
    commit_trends: Dict[str, Any] = {}

class LineEditStats(BaseModel):
    """Line edit statistics model"""
    total_lines_added: int = 0
    total_lines_deleted: int = 0
    total_files_changed: int = 0
    average_lines_per_commit: float = 0.0
    largest_single_edit: int = 0
    edit_frequency: Dict[str, int] = {}

class TabAcceptanceStats(BaseModel):
    """Tab acceptance statistics model"""
    total_suggestions: int = 0
    accepted_suggestions: int = 0
    rejected_suggestions: int = 0
    acceptance_rate: float = 0.0
    daily_acceptance: Dict[str, Any] = {}
    language_acceptance: Dict[str, Any] = {}
    file_type_acceptance: Dict[str, Any] = {}

class LanguageStats(BaseModel):
    """Language statistics model"""
    language: str
    event_count: int = 0
    total_lines_modified: int = 0
    accepted_count: int = 0
    percentage: float = 0.0
    color: str = "#000000"

class CopilotEvent(BaseModel):
    """Copilot event model"""
    event_type: str
    user_id: Optional[str] = None
    repository_id: Optional[str] = None
    event_data: Optional[Dict[str, Any]] = None
    file_path: Optional[str] = None
    language: Optional[str] = None
    lines_added: int = 0
    lines_deleted: int = 0
    lines_modified: int = 0
    suggestion_id: Optional[str] = None
    accepted: Optional[bool] = None
    timestamp: datetime = datetime.now()

class AnalyticsRequest(BaseModel):
    """Analytics request model"""
    user_id: Optional[str] = None
    repository_id: Optional[str] = None
    days: int = 30
    team_name: Optional[str] = None

class GraphQLQueryRequest(BaseModel):
    """GraphQL query request model"""
    query: str
    variables: Optional[Dict[str, Any]] = None

class ExportRequest(BaseModel):
    """Export request model"""
    data_type: str  # 'usage', 'users', 'repositories', 'line_edits', 'tab_acceptance'
    format: str = 'csv'  # 'csv', 'json', 'excel'
    filters: Optional[Dict[str, Any]] = None
    date_range: Optional[Dict[str, str]] = None
