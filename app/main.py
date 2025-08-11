from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import logging
from dotenv import load_dotenv

from app.graphql.client import GitHubGraphQLClient
from app.services.analytics import AnalyticsService
from app.services.github import GitHubService
from app.utils.cache import RedisCache
from app.models.analytics import UsageStats, UserAnalytics, RepositoryAnalytics

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="GitHub Copilot Enterprise Analytics",
    description="Analytics API for GitHub Copilot Enterprise usage",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:8501").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
github_client = GitHubGraphQLClient()
analytics_service = AnalyticsService(github_client)
github_service = GitHubService(github_client)
cache = RedisCache()

# Pydantic models for API requests/responses
class AnalyticsRequest(BaseModel):
    user_id: Optional[str] = None
    repository_id: Optional[str] = None
    days: int = 30
    team_name: Optional[str] = None

class GraphQLQueryRequest(BaseModel):
    query: str
    variables: Optional[Dict[str, Any]] = None

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "GitHub Copilot Enterprise Analytics API", "status": "healthy"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        # Test GitHub API connection
        await github_client.test_connection()
        return {
            "status": "healthy",
            "github_api": "connected",
            "cache": "available" if cache.is_available() else "unavailable"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")

@app.get("/api/analytics/usage")
async def get_usage_stats(
    request: AnalyticsRequest = Depends(),
    background_tasks: BackgroundTasks = None
):
    """Get overall usage statistics"""
    try:
        cache_key = f"usage_stats_{request.user_id}_{request.repository_id}_{request.days}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            return JSONResponse(content=cached_data)
        
        stats = await analytics_service.get_usage_stats(
            user_id=request.user_id,
            repository_id=request.repository_id,
            days=request.days,
            team_name=request.team_name
        )
        
        # Cache the result
        if background_tasks:
            background_tasks.add_task(cache.set, cache_key, stats, ttl=3600)
        
        return stats
    except Exception as e:
        logger.error(f"Error getting usage stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve usage statistics")

@app.get("/api/analytics/users")
async def get_user_analytics(
    request: AnalyticsRequest = Depends()
):
    """Get user-specific analytics"""
    try:
        cache_key = f"user_analytics_{request.user_id}_{request.days}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            return JSONResponse(content=cached_data)
        
        analytics = await analytics_service.get_user_analytics(
            user_id=request.user_id,
            days=request.days
        )
        
        # Cache the result
        await cache.set(cache_key, analytics, ttl=1800)
        
        return analytics
    except Exception as e:
        logger.error(f"Error getting user analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user analytics")

@app.get("/api/analytics/repos")
async def get_repository_analytics(
    request: AnalyticsRequest = Depends()
):
    """Get repository-specific analytics"""
    try:
        cache_key = f"repo_analytics_{request.repository_id}_{request.days}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            return JSONResponse(content=cached_data)
        
        analytics = await analytics_service.get_repository_analytics(
            repository_id=request.repository_id,
            days=request.days
        )
        
        # Cache the result
        await cache.set(cache_key, analytics, ttl=1800)
        
        return analytics
    except Exception as e:
        logger.error(f"Error getting repository analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve repository analytics")

@app.get("/api/analytics/line-edits")
async def get_line_edit_stats(
    request: AnalyticsRequest = Depends()
):
    """Get line edit statistics"""
    try:
        cache_key = f"line_edits_{request.user_id}_{request.repository_id}_{request.days}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            return JSONResponse(content=cached_data)
        
        stats = await analytics_service.get_line_edit_stats(
            user_id=request.user_id,
            repository_id=request.repository_id,
            days=request.days
        )
        
        # Cache the result
        await cache.set(cache_key, stats, ttl=1800)
        
        return stats
    except Exception as e:
        logger.error(f"Error getting line edit stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve line edit statistics")

@app.get("/api/analytics/tab-acceptance")
async def get_tab_acceptance_stats(
    request: AnalyticsRequest = Depends()
):
    """Get tab acceptance statistics"""
    try:
        cache_key = f"tab_acceptance_{request.user_id}_{request.repository_id}_{request.days}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            return JSONResponse(content=cached_data)
        
        stats = await analytics_service.get_tab_acceptance_stats(
            user_id=request.user_id,
            repository_id=request.repository_id,
            days=request.days
        )
        
        # Cache the result
        await cache.set(cache_key, stats, ttl=1800)
        
        return stats
    except Exception as e:
        logger.error(f"Error getting tab acceptance stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve tab acceptance statistics")

@app.get("/api/analytics/languages")
async def get_language_stats(
    request: AnalyticsRequest = Depends()
):
    """Get language-specific statistics"""
    try:
        cache_key = f"language_stats_{request.user_id}_{request.repository_id}_{request.days}"
        cached_data = await cache.get(cache_key)
        
        if cached_data:
            return JSONResponse(content=cached_data)
        
        stats = await analytics_service.get_language_stats(
            user_id=request.user_id,
            repository_id=request.repository_id,
            days=request.days
        )
        
        # Cache the result
        await cache.set(cache_key, stats, ttl=3600)
        
        return stats
    except Exception as e:
        logger.error(f"Error getting language stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve language statistics")

@app.post("/api/graphql/query")
async def execute_graphql_query(request: GraphQLQueryRequest):
    """Execute custom GraphQL queries"""
    try:
        result = await github_client.execute_query(
            request.query,
            variables=request.variables
        )
        return result
    except Exception as e:
        logger.error(f"Error executing GraphQL query: {e}")
        raise HTTPException(status_code=500, detail="Failed to execute GraphQL query")

@app.get("/api/users")
async def get_users():
    """Get all users"""
    try:
        users = await github_service.get_users()
        return users
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve users")

@app.get("/api/repositories")
async def get_repositories():
    """Get all repositories"""
    try:
        repositories = await github_service.get_repositories()
        return repositories
    except Exception as e:
        logger.error(f"Error getting repositories: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve repositories")

@app.get("/api/teams")
async def get_teams():
    """Get all teams"""
    try:
        teams = await github_service.get_teams()
        return teams
    except Exception as e:
        logger.error(f"Error getting teams: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve teams")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )
