# Quick Start Guide

Get the School Finance Dashboard API running in 5 minutes.

## Prerequisites

- Python 3.8+
- Public Google Sheet with P&L data

## Setup (2 minutes)

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Create Environment File
```bash
cp .env.example .env
```

### 3. Start Server
```bash
python run.py
```

You'll see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Test the API (1 minute)

### In another terminal:
```bash
python test_api.py
```

Or use curl:
```bash
# Health check
curl http://localhost:8000/health

# List schools
curl http://localhost:8000/api/schools

# Get school report
curl http://localhost:8000/api/schools/auezov/report
```

## View Interactive API Docs

Open browser: `http://localhost:8000/docs`

- Try all endpoints
- See request/response examples
- Download OpenAPI spec

## Next Steps

### 1. Read Documentation
- **README.md** - Features, endpoints, data structure
- **API_EXAMPLES.md** - cURL, Python, TypeScript examples
- **DEPLOYMENT.md** - Docker, cloud platforms

### 2. Add Your School
```bash
curl -X POST http://localhost:8000/api/schools \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My School",
    "spreadsheet_id": "YOUR_SHEET_ID",
    "plan_gid": 123456,
    "fact_gid": 234567,
    "extract_gid": 345678
  }'
```

### 3. Get Full Report
```bash
curl http://localhost:8000/api/schools/my_school/report
```

## Troubleshooting

### Can't connect to API?
```bash
# Check if server is running
ps aux | grep "python run.py"

# Check port 8000 is not in use
netstat -tulpn | grep 8000
```

### "School not found"?
```bash
# List configured schools
curl http://localhost:8000/api/schools

# Default school is: auezov
```

### "Failed to fetch sheet"?
1. Verify Google Sheet is **public** (share link works)
2. Check spreadsheet ID is correct
3. Check GID (sheet tab ID) matches actual sheet
4. Test connection: `curl "https://docs.google.com/spreadsheets/d/SHEET_ID/gviz/tq?tqx=out:csv&gid=GID"`

## API Endpoints

```
GET    /health                              # Health check
GET    /api/schools                         # List schools
POST   /api/schools                         # Add school
GET    /api/schools/{school_id}/report      # Full report
GET    /api/schools/{school_id}/pnl         # P&L only
GET    /api/owner/dashboard                 # All schools summary
```

## Project Structure

```
backend/
├── app/
│   ├── main.py          # FastAPI app
│   ├── models.py        # Data models
│   ├── config.py        # Config management
│   ├── services/        # Business logic
│   │   ├── extract.py   # Google Sheets
│   │   └── analysis.py  # Financial analysis
│   └── routes/
│       └── api.py       # Endpoints
├── requirements.txt     # Dependencies
├── run.py              # Launcher
├── test_api.py         # Tests
├── README.md           # Full docs
├── DEPLOYMENT.md       # Deploy guide
└── API_EXAMPLES.md     # Examples
```

## Key Features

✓ Real-time Google Sheets integration
✓ Plan vs fact financial analysis
✓ KPI tracking (EBITDA > 30% revenue)
✓ AI-generated Russian recommendations
✓ Multi-school support
✓ Action planning
✓ Production-ready code

## Development

### Auto-reload on changes
```bash
python run.py --reload
```

### Run tests
```bash
python test_api.py
```

### Debug mode
```bash
# Set in .env
DEBUG=True

# Or run with Python debugging
python -m pdb run.py
```

## Deploy to Production

### Docker
```bash
docker build -t school-finance-api .
docker run -p 8000:8000 school-finance-api
```

### Cloud (easiest)
See DEPLOYMENT.md for Heroku, AWS, Google Cloud, Azure options.

## Get Help

1. **Setup issues?** → README.md Installation section
2. **How to use API?** → API_EXAMPLES.md
3. **Deployment?** → DEPLOYMENT.md
4. **Full overview?** → PROJECT_SUMMARY.md

## Example Response

```bash
curl http://localhost:8000/api/schools/auezov/report
```

Returns:
```json
{
  "school_id": "auezov",
  "school_name": "Auezov School",
  "period": "Aug 2025 - Jul 2026",
  "summary": {
    "total_revenue": 130000000,
    "total_net_profit": 5800000,
    "average_net_margin": 4.46,
    "kpi_compliance_pct": 83.3
  },
  "recommendations": [
    "• Снижение количества учеников на 8.5%",
    "  Действие: Пересмотреть программу удержания..."
  ],
  "pnl_rows": [...],
  "kpi_data": [...],
  "action_plan": [...]
}
```

## Data Flow

```
Google Sheets
     ↓
[extract.py] fetches CSV
     ↓
[analysis.py] calculates deviations & KPIs
     ↓
[api.py] formats response
     ↓
Frontend/Dashboard
```

## What's Included

✓ Complete FastAPI backend
✓ Google Sheets integration
✓ Financial analysis engine
✓ Multi-school support
✓ REST API with 6 endpoints
✓ Async/concurrent request handling
✓ Error handling & logging
✓ Pydantic validation
✓ CORS middleware
✓ Health checks
✓ 13K+ lines of documentation
✓ API test suite
✓ Docker-ready
✓ Production deployment guides

## Default School

**Auezov School**
- Public Google Sheet with sample P&L data
- 12-month period (Aug 2025 - Jul 2026)
- Ready to test immediately

Get report: `curl http://localhost:8000/api/schools/auezov/report`

## Common Tasks

### Check server is running
```bash
curl http://localhost:8000/health
```

### Get list of schools
```bash
curl http://localhost:8000/api/schools
```

### Get financial report
```bash
curl http://localhost:8000/api/schools/auezov/report | jq '.'
```

### Add new school
```bash
curl -X POST http://localhost:8000/api/schools \
  -H "Content-Type: application/json" \
  -d '{"name":"School","spreadsheet_id":"ID","plan_gid":1,"fact_gid":2,"extract_gid":3}'
```

### Get aggregated dashboard
```bash
curl http://localhost:8000/api/owner/dashboard
```

## Ready to Build?

Start integrating with your frontend:
- All endpoints documented in API_EXAMPLES.md
- Swagger UI available at `/docs`
- OpenAPI spec at `/openapi.json`

## Questions?

See the full documentation:
- Technical details → README.md
- API usage → API_EXAMPLES.md
- Deployment → DEPLOYMENT.md
- Architecture → PROJECT_SUMMARY.md

Happy analyzing! 🚀
