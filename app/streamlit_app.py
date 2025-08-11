import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure the page
st.set_page_config(
    page_title="GitHub Copilot Enterprise Analytics",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

def make_api_request(endpoint: str, params: dict = None) -> dict:
    """Make API request to FastAPI backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed: {e}")
        return {}

def main():
    st.title("🤖 GitHub Copilot Enterprise Analytics Dashboard")
    st.markdown("---")
    
    # Sidebar configuration
    st.sidebar.header("Configuration")
    
    # Time period selection
    days = st.sidebar.slider("Time Period (Days)", 7, 90, 30)
    
    # Filter options
    filter_type = st.sidebar.selectbox(
        "Filter by",
        ["All", "User", "Repository", "Team"]
    )
    
    user_id = None
    repository_id = None
    team_name = None
    
    if filter_type == "User":
        user_id = st.sidebar.text_input("GitHub Username")
    elif filter_type == "Repository":
        repository_id = st.sidebar.text_input("Repository (owner/repo)")
    elif filter_type == "Team":
        team_name = st.sidebar.text_input("Team Name")
    
    # Main dashboard
    if st.sidebar.button("Refresh Data", type="primary"):
        st.cache_data.clear()
    
    # Dashboard sections
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", 
        "👤 User Analytics", 
        "📁 Repository Analytics",
        "⌨️ Line Edit Analysis",
        "✅ Tab Acceptance"
    ])
    
    with tab1:
        show_overview(days, user_id, repository_id, team_name)
    
    with tab2:
        show_user_analytics(days, user_id)
    
    with tab3:
        show_repository_analytics(days, repository_id)
    
    with tab4:
        show_line_edit_analysis(days, user_id, repository_id)
    
    with tab5:
        show_tab_acceptance_analysis(days, user_id, repository_id)

def show_overview(days: int, user_id: str = None, repository_id: str = None, team_name: str = None):
    """Show overview dashboard"""
    st.header("📊 Overview")
    
    # Get usage statistics
    params = {"days": days}
    if user_id:
        params["user_id"] = user_id
    elif repository_id:
        params["repository_id"] = repository_id
    elif team_name:
        params["team_name"] = team_name
    
    usage_stats = make_api_request("/api/analytics/usage", params)
    
    if not usage_stats:
        st.warning("No data available. Please check your configuration.")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Commits",
            f"{usage_stats.get('total_commits', 0):,}",
            delta=f"+{usage_stats.get('total_additions', 0):,} additions"
        )
    
    with col2:
        st.metric(
            "Lines of Code",
            f"{usage_stats.get('total_additions', 0):,}",
            delta=f"-{usage_stats.get('total_deletions', 0):,} deletions"
        )
    
    with col3:
        st.metric(
            "Files Changed",
            f"{usage_stats.get('total_files_changed', 0):,}",
            delta=""
        )
    
    with col4:
        copilot_commits = usage_stats.get('copilot_related_commits', 0)
        total_commits = usage_stats.get('total_commits', 1)
        copilot_percentage = (copilot_commits / total_commits * 100) if total_commits > 0 else 0
        st.metric(
            "Copilot Usage",
            f"{copilot_percentage:.1f}%",
            delta=f"{copilot_commits} commits"
        )
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Activity Over Time")
        if usage_stats.get('daily_activity'):
            df = pd.DataFrame(usage_stats['daily_activity']).T.reset_index()
            df.columns = ['Date', 'Commits', 'Additions', 'Deletions']
            df['Date'] = pd.to_datetime(df['Date'])
            
            fig = px.line(df, x='Date', y=['Additions', 'Deletions'], 
                         title="Daily Code Changes")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Language Breakdown")
        if usage_stats.get('language_breakdown'):
            languages = usage_stats['language_breakdown']
            df = pd.DataFrame([
                {'Language': lang, 'Percentage': data.get('percentage', 0)}
                for lang, data in languages.items()
            ])
            
            fig = px.pie(df, values='Percentage', names='Language', 
                        title="Code by Language")
            st.plotly_chart(fig, use_container_width=True)
    
    # Copilot usage details
    st.subheader("🤖 Copilot Usage Analysis")
    
    copilot_stats = usage_stats.get('copilot_usage', {})
    if copilot_stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Copilot Mentions", copilot_stats.get('copilot_mentions', 0))
        
        with col2:
            st.metric("AI-Generated Commits", copilot_stats.get('ai_generated_commits', 0))
        
        with col3:
            st.metric("Suggestion Acceptance", copilot_stats.get('suggestion_acceptance', 0))
        
        with col4:
            st.metric("Auto-Completion Usage", copilot_stats.get('auto_completion_usage', 0))

def show_user_analytics(days: int, user_id: str = None):
    """Show user-specific analytics"""
    st.header("👤 User Analytics")
    
    if not user_id:
        st.info("Please enter a GitHub username in the sidebar to view user analytics.")
        return
    
    # Get user analytics
    params = {"days": days}
    if user_id:
        params["user_id"] = user_id
    
    user_analytics = make_api_request("/api/analytics/users", params)
    
    if not user_analytics:
        st.warning("No user data available.")
        return
    
    # User information
    user_info = user_analytics.get('user', {})
    st.subheader(f"User: {user_info.get('login', 'Unknown')}")
    
    # Activity summary
    activity = user_analytics.get('activity_summary', {})
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Commits", f"{activity.get('total_commits', 0):,}")
    
    with col2:
        st.metric("Lines Added", f"{activity.get('total_additions', 0):,}")
    
    with col3:
        st.metric("Lines Deleted", f"{activity.get('total_deletions', 0):,}")
    
    with col4:
        st.metric("Net Lines", f"{activity.get('net_lines', 0):,}")
    
    # Productivity metrics
    productivity = user_analytics.get('productivity_metrics', {})
    st.subheader("Productivity Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Commits/Day", f"{productivity.get('commits_per_day', 0):.2f}")
    
    with col2:
        st.metric("PR Reviews", productivity.get('pull_request_reviews', 0))
    
    with col3:
        st.metric("Issues Created", productivity.get('issues_created', 0))
    
    with col4:
        st.metric("Repositories", productivity.get('repositories_contributed', 0))
    
    # Language preferences
    languages = user_analytics.get('language_preferences', {})
    if languages:
        st.subheader("Language Preferences")
        
        df = pd.DataFrame([
            {'Language': lang, 'Count': data.get('count', 0)}
            for lang, data in languages.items()
        ])
        
        fig = px.bar(df, x='Language', y='Count', title="Repository Languages")
        st.plotly_chart(fig, use_container_width=True)
    
    # Repository breakdown
    repositories = user_analytics.get('repositories', [])
    if repositories:
        st.subheader("Repository Activity")
        
        repo_data = []
        for repo in repositories:
            if 'activity' in repo:
                repo_data.append({
                    'Repository': repo['name'],
                    'Commits': repo['activity'].get('total_commits', 0),
                    'Additions': repo['activity'].get('total_additions', 0),
                    'Deletions': repo['activity'].get('total_deletions', 0)
                })
        
        if repo_data:
            df = pd.DataFrame(repo_data)
            st.dataframe(df, use_container_width=True)

def show_repository_analytics(days: int, repository_id: str = None):
    """Show repository-specific analytics"""
    st.header("📁 Repository Analytics")
    
    if not repository_id:
        st.info("Please enter a repository (owner/repo) in the sidebar to view repository analytics.")
        return
    
    # Get repository analytics
    params = {"days": days}
    if repository_id:
        params["repository_id"] = repository_id
    
    repo_analytics = make_api_request("/api/analytics/repos", params)
    
    if not repo_analytics:
        st.warning("No repository data available.")
        return
    
    # Repository information
    repo_info = repo_analytics.get('repository', {})
    st.subheader(f"Repository: {repo_info.get('name', 'Unknown')}")
    
    # Activity summary
    activity = repo_analytics.get('activity_summary', {})
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Commits", f"{activity.get('total_commits', 0):,}")
    
    with col2:
        st.metric("Lines Added", f"{activity.get('total_additions', 0):,}")
    
    with col3:
        st.metric("Lines Deleted", f"{activity.get('total_deletions', 0):,}")
    
    with col4:
        st.metric("Files Changed", f"{activity.get('total_files_changed', 0):,}")
    
    # Language breakdown
    languages = repo_analytics.get('language_breakdown', {})
    if languages:
        st.subheader("Language Breakdown")
        
        col1, col2 = st.columns(2)
        
        with col1:
            df = pd.DataFrame([
                {'Language': lang, 'Percentage': data.get('percentage', 0)}
                for lang, data in languages.items()
            ])
            
            fig = px.pie(df, values='Percentage', names='Language')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.dataframe(df, use_container_width=True)
    
    # Contributor activity
    contributors = repo_analytics.get('contributor_activity', {})
    if contributors:
        st.subheader("Contributor Activity")
        
        contributor_data = []
        for login, data in contributors.items():
            contributor_data.append({
                'User': login,
                'Commits': data.get('commits', 0),
                'Additions': data.get('additions', 0),
                'Deletions': data.get('deletions', 0)
            })
        
        df = pd.DataFrame(contributor_data)
        st.dataframe(df, use_container_width=True)
    
    # Commit trends
    trends = repo_analytics.get('commit_trends', {})
    if trends:
        st.subheader("Commit Trends")
        
        trend_data = []
        for date, data in trends.items():
            trend_data.append({
                'Date': date,
                'Commits': data.get('commits', 0),
                'Additions': data.get('additions', 0),
                'Deletions': data.get('deletions', 0)
            })
        
        df = pd.DataFrame(trend_data)
        df['Date'] = pd.to_datetime(df['Date'])
        
        fig = px.line(df, x='Date', y=['Additions', 'Deletions'], 
                     title="Daily Commit Activity")
        st.plotly_chart(fig, use_container_width=True)

def show_line_edit_analysis(days: int, user_id: str = None, repository_id: str = None):
    """Show line edit analysis"""
    st.header("⌨️ Line Edit Analysis")
    
    if not user_id and not repository_id:
        st.info("Please select a user or repository in the sidebar to view line edit analysis.")
        return
    
    # Get line edit statistics
    params = {"days": days}
    if user_id:
        params["user_id"] = user_id
    elif repository_id:
        params["repository_id"] = repository_id
    
    line_edit_stats = make_api_request("/api/analytics/line-edits", params)
    
    if not line_edit_stats or 'error' in line_edit_stats:
        st.warning("No line edit data available.")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Lines Added", f"{line_edit_stats.get('total_lines_added', 0):,}")
    
    with col2:
        st.metric("Lines Deleted", f"{line_edit_stats.get('total_lines_deleted', 0):,}")
    
    with col3:
        st.metric("Files Changed", f"{line_edit_stats.get('total_files_changed', 0):,}")
    
    with col4:
        st.metric("Avg Lines/Commit", f"{line_edit_stats.get('average_lines_per_commit', 0):.1f}")
    
    # Largest single edit
    largest_edit = line_edit_stats.get('largest_single_edit', 0)
    st.metric("Largest Single Edit", f"{largest_edit:,} lines")
    
    # Edit frequency analysis
    edit_frequency = line_edit_stats.get('edit_frequency', {})
    if edit_frequency:
        st.subheader("Edit Frequency Analysis")
        
        df = pd.DataFrame([
            {'Size': size, 'Count': count}
            for size, count in edit_frequency.items()
        ])
        
        fig = px.bar(df, x='Size', y='Count', title="Edit Size Distribution")
        st.plotly_chart(fig, use_container_width=True)

def show_tab_acceptance_analysis(days: int, user_id: str = None, repository_id: str = None):
    """Show tab acceptance analysis"""
    st.header("✅ Tab Acceptance Analysis")
    
    if not user_id and not repository_id:
        st.info("Please select a user or repository in the sidebar to view tab acceptance analysis.")
        return
    
    # Get tab acceptance statistics
    params = {"days": days}
    if user_id:
        params["user_id"] = user_id
    elif repository_id:
        params["repository_id"] = repository_id
    
    acceptance_stats = make_api_request("/api/analytics/tab-acceptance", params)
    
    if not acceptance_stats:
        st.warning("No tab acceptance data available.")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Suggestions", acceptance_stats.get('total_suggestions', 0))
    
    with col2:
        st.metric("Accepted", acceptance_stats.get('accepted_suggestions', 0))
    
    with col3:
        st.metric("Rejected", acceptance_stats.get('rejected_suggestions', 0))
    
    with col4:
        acceptance_rate = acceptance_stats.get('acceptance_rate', 0)
        st.metric("Acceptance Rate", f"{acceptance_rate:.1f}%")
    
    # Acceptance rate visualization
    accepted = acceptance_stats.get('accepted_suggestions', 0)
    rejected = acceptance_stats.get('rejected_suggestions', 0)
    
    if accepted + rejected > 0:
        fig = go.Figure(data=[go.Pie(
            labels=['Accepted', 'Rejected'],
            values=[accepted, rejected],
            hole=0.3
        )])
        fig.update_layout(title="Suggestion Acceptance Rate")
        st.plotly_chart(fig, use_container_width=True)
    
    # Daily acceptance trends
    daily_acceptance = acceptance_stats.get('daily_acceptance', {})
    if daily_acceptance:
        st.subheader("Daily Acceptance Trends")
        
        df = pd.DataFrame([
            {'Date': date, 'Accepted': data.get('accepted', 0), 'Rejected': data.get('rejected', 0)}
            for date, data in daily_acceptance.items()
        ])
        
        if not df.empty:
            df['Date'] = pd.to_datetime(df['Date'])
            df['Total'] = df['Accepted'] + df['Rejected']
            df['Acceptance_Rate'] = (df['Accepted'] / df['Total'] * 100).fillna(0)
            
            fig = px.line(df, x='Date', y='Acceptance_Rate', 
                         title="Daily Acceptance Rate")
            st.plotly_chart(fig, use_container_width=True)
    
    # Language acceptance analysis
    language_acceptance = acceptance_stats.get('language_acceptance', {})
    if language_acceptance:
        st.subheader("Acceptance by Language")
        
        df = pd.DataFrame([
            {'Language': lang, 'Acceptance_Rate': data.get('acceptance_rate', 0)}
            for lang, data in language_acceptance.items()
        ])
        
        fig = px.bar(df, x='Language', y='Acceptance_Rate', 
                     title="Acceptance Rate by Programming Language")
        st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()
