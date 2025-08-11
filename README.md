# GitHub Copilot Enterprise Analytics Dashboard

A comprehensive analytics dashboard for GitHub Copilot Enterprise usage built with FastAPI backend and Streamlit frontend, leveraging the GitHub GraphQL API.

## Features

- **Real-time Analytics**: Live tracking of Copilot usage across your enterprise
- **Line of Agent Edit Tracking**: Monitor lines of code edited with Copilot assistance
- **Tab Acceptance Analytics**: Track suggestion acceptance rates and patterns
- **User Activity Monitoring**: Individual and team-wide usage statistics
- **Repository Analytics**: Per-repository usage insights
- **Interactive Dashboards**: Beautiful visualizations with Streamlit
- **GraphQL Integration**: Direct integration with GitHub's GraphQL API
- **Export Capabilities**: Generate reports in various formats

## Architecture

- **Backend**: FastAPI with async GraphQL queries
- **Frontend**: Streamlit for interactive dashboards
- **Data Source**: GitHub GraphQL API
- **Caching**: Redis for performance optimization
- **Background Tasks**: Celery for data processing

## Quick Start

1. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:

   ```bash
   cp .env.example .env
   # Edit .env with your GitHub Enterprise settings
   ```

3. **Start the FastAPI backend**:

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Start the Streamlit frontend**:

   ```bash
   streamlit run app/streamlit_app.py --server.port 8501
   ```

5. **Access the dashboard**:
   - Backend API: http://localhost:8000
   - Frontend Dashboard: http://localhost:8501
   - API Documentation: http://localhost:8000/docs

## Configuration

### Environment Variables

- `GITHUB_ENTERPRISE_URL`: Your GitHub Enterprise instance URL
- `GITHUB_TOKEN`: Personal access token with appropriate permissions
- `DATABASE_URL`: PostgreSQL connection string (optional)
- `SECRET_KEY`: Secret key for JWT tokens

### Required GitHub Permissions

- `repo` (Full control of private repositories)
- `read:org` (Read organization data)
- `read:user` (Read user profile data)
- `read:enterprise` (Read enterprise data)

## GraphQL Queries

The application uses GitHub's GraphQL API to fetch:

- Repository activity and commit data
- User activity and Copilot interactions
- Organization and team information
- Real-time usage statistics

## Dashboard Elements

1. **Line of Agent Edit**: Tracks lines of code edited with Copilot
2. **Tab Acceptance Rate**: Percentage of accepted suggestions
3. **User Activity**: Individual usage patterns
4. **Repository Analytics**: Per-repository usage statistics
5. **Time-based Trends**: Usage patterns over time
6. **Team Comparisons**: Cross-team usage analysis

## API Endpoints

- `GET /api/analytics/usage` - Get usage statistics
- `GET /api/analytics/users` - Get user-specific analytics
- `GET /api/analytics/repos` - Get repository-specific analytics
- `POST /api/analytics/export` - Export analytics data
- `GET /api/graphql/query` - Execute custom GraphQL queries

## Development

### Project Structure

```
app/
├── main.py                 # FastAPI application
├── streamlit_app.py        # Streamlit dashboard
├── graphql/
│   ├── client.py          # GraphQL client
│   └── queries.py         # GraphQL queries
├── models/
│   ├── analytics.py       # Analytics models
│   └── user.py           # User models
├── services/
│   ├── analytics.py       # Analytics service
│   └── github.py         # GitHub service
└── utils/
    └── helpers.py        # Helper functions
```

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
black app/
flake8 app/
mypy app/
```
