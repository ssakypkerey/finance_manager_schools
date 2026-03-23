# School Finance Dashboard - Backend API

FastAPI backend for school finance analytics. Reads P&L data from public Google Sheets and provides REST API endpoints for dashboard visualization.

## Features

- **Google Sheets Integration**: Real-time P&L data extraction from public Google Sheets
- **Financial Analysis**: Automatic plan vs. fact comparison, deviation calculation, KPI tracking
- **Multi-School Support**: Manage multiple schools with different Google Sheets configurations
- **Smart Recommendations**: AI-generated Russian-language recommendations based on financial variances
- **Action Planning**: Prioritized action items for management
- **Owner Dashboard**: Aggregated view across all schools

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application setup
│   ├── models.py            # Pydantic data models
│   ├── config.py            # Configuration and school management
│   ├── services/
│   │   ├── extract.py       # Google Sheets data extraction
│   │   └── analysis.py      # Financial analysis and KPI calculation
│   └── routes/
│       └── api.py           # API endpoint definitions
├── requirements.txt         # Python dependencies
├── run.py                   # Server startup script
└── README.md               # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip or poetry

### Setup

1. Clone and navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy environment template:
```bash
cp .env.example .env
```

## Running the Server

### Development Mode (with auto-reload)
```bash
python run.py --reload
```

### Production Mode
```bash
python run.py
```

### Custom Host/Port
```bash
python run.py --host 127.0.0.1 --port 8001
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

## API Endpoints

### Schools Management

#### List Schools
```
GET /api/schools
```

Returns list of configured schools.

**Response:**
```json
[
  {
    "id": "auezov",
    "name": "Auezov School",
    "spreadsheet_id": "1NXZDe1Sb3ScofJUncnWLd-kYXmpm9bMSr_W9BeQy7Vo"
  }
]
```

#### Add School
```
POST /api/schools
```

Add new school configuration.

**Request:**
```json
{
  "name": "New School",
  "spreadsheet_id": "SHEET_ID",
  "plan_gid": 503847709,
  "fact_gid": 9587694,
  "extract_gid": 1166879238
}
```

**Response:**
```json
{
  "id": "new_school",
  "name": "New School",
  "status": "created"
}
```

### Reports

#### Get Full School Report
```
GET /api/schools/{school_id}/report
```

Get comprehensive report with P&L analysis, KPIs, and recommendations.

**Example:** `GET /api/schools/auezov/report`

**Response:**
```json
{
  "school_id": "auezov",
  "school_name": "Auezov School",
  "period": "Aug 2025 - Jul 2026",
  "months": ["Aug 2025", "Sep 2025", ...],
  "pnl_rows": [
    {
      "label": "ВЫРУЧКА",
      "plan_values": [10000000, 11000000, ...],
      "fact_values": [9500000, 10800000, ...],
      "deviation": [-500000, -200000, ...],
      "deviation_pct": [-5.0, -1.8, ...]
    }
  ],
  "kpi_data": [
    {
      "month": "Aug 2025",
      "revenue": 9500000,
      "ebitda": 2500000,
      "ebitda_no_rent": 9500000,
      "ebitda_no_rent_pct": 32.1,
      "kpi_met": true
    }
  ],
  "summary": {
    "total_revenue": 130000000,
    "total_net_profit": 5000000,
    "average_net_margin": 3.8,
    "kpi_compliance_pct": 83.3,
    "months_analyzed": 12
  },
  "recommendations": [
    "• Снижение количества учеников на 8.5% во втором месяце",
    "  Действие: Пересмотреть программу удержания учеников..."
  ],
  "action_plan": [
    {
      "priority": 1,
      "action": "Провести срочный аудит операционных расходов",
      "responsible": "Директор",
      "deadline": "немедленно",
      "expected_impact": "Выявление и контроль непредвиденных расходов"
    }
  ]
}
```

#### Get P&L Data Only
```
GET /api/schools/{school_id}/pnl
```

Get P&L plan vs fact data with deviations.

#### Get Owner Dashboard
```
GET /api/owner/dashboard
```

Get aggregated summary across all schools.

**Response:**
```json
{
  "schools": [
    {
      "id": "auezov",
      "name": "Auezov School",
      "revenue": 130000000,
      "ebitda": 25000000,
      "kpi_compliance_pct": 83.3
    }
  ],
  "total_revenue": 130000000,
  "total_ebitda": 25000000,
  "average_kpi_compliance": 83.3,
  "critical_issues": [],
  "overall_recommendations": []
}
```

## Data Models

### SchoolConfig
School configuration for data fetching from Google Sheets.

```python
{
  "id": str,                  # Unique identifier
  "name": str,                # School name
  "spreadsheet_id": str,      # Google Sheets document ID
  "plan_gid": int,            # Sheet GID for plan data
  "fact_gid": int,            # Sheet GID for actual data
  "extract_gid": int          # Sheet GID for raw transactions
}
```

### PnLRow
Individual row from P&L statement with plan vs fact comparison.

```python
{
  "label": str,               # Row label (e.g., "ВЫРУЧКА", "ФОТ")
  "plan_values": [float],     # Planned values for 12 months
  "fact_values": [float],     # Actual values for 12 months
  "deviation": [float],       # Absolute deviation (fact - plan)
  "deviation_pct": [float]    # Percentage deviation
}
```

### MonthlyKPI
Monthly KPI metrics for tracking performance.

```python
{
  "month": str,               # Month (e.g., "Aug 2025")
  "revenue": float,           # Total revenue
  "ebitda": float,            # EBITDA
  "ebitda_no_rent": float,    # EBITDA without rent
  "ebitda_no_rent_pct": float,# EBITDA without rent as % of revenue
  "kpi_met": bool,            # Whether KPI threshold (>30%) is met
  "issues": [str] | null      # Issues found
}
```

## Key Business Logic

### KPI Calculation
- **Target**: EBITDA (without rent) > 30% of revenue per month
- **Formula**: `EBITDA_no_rent = EBITDA + Rent`
- **Percentage**: `(EBITDA_no_rent / Revenue) * 100`
- **Status**: KPI met if percentage > 30%

### Deviation Analysis
- **Absolute**: `Fact - Plan`
- **Percentage**: `(Deviation / |Plan|) * 100`
- **Critical Thresholds**:
  - Student attrition > 10%: Flagged
  - Tuition shortfall > 15%: Flagged
  - Government funding gap > 20%: Flagged
  - Margin shortfall > 10%: Flagged

### Recommendations Generation
System identifies top 3 problem areas:
1. Student attrition issues
2. Revenue shortfalls (tuition, government funding)
3. Cost overruns and margin compression

Each recommendation includes:
- Problem description with quantified impact
- Suggested corrective action
- Expected business impact

## Google Sheets Integration

### Data Format
The backend expects Google Sheets with following structure:

**Row 1:** Years (2025, 2025, ..., 2026, 2026)
**Row 2:** Months (8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7)
**Columns A-C:** Labels/descriptions
**Columns D-O:** 12 monthly data points

### Key Rows (1-indexed)
- Row 7: Revenue (ВЫРУЧКА)
- Row 8: Student Count (Количество учеников)
- Row 28: Variable COGS (Переменные себестоимость)
- Row 45: Gross Profit (ВАЛОВАЯ ПРИБЫЛЬ)
- Row 51: Margin (МАРЖИНАЛЬНАЯ ПРИБЫЛЬ)
- Row 59: Rent (Аренда)
- Row 69: EBITDA
- Row 76: Net Profit (ЧИСТАЯ ПРИБЫЛЬ)

### Number Format
- Thousands separator: space (e.g., "77 808 586")
- Decimal separator: comma (e.g., "12,5" for percentages)
- Parser automatically converts to float

## School Persistence

School configurations are persisted to `schools.json` file. Default configuration includes the Auezov school.

### Example schools.json
```json
{
  "schools": [
    {
      "id": "auezov",
      "name": "Auezov School",
      "spreadsheet_id": "1NXZDe1Sb3ScofJUncnWLd-kYXmpm9bMSr_W9BeQy7Vo",
      "plan_gid": 503847709,
      "fact_gid": 9587694,
      "extract_gid": 1166879238
    }
  ]
}
```

## Error Handling

The API includes comprehensive error handling:

- **404 Not Found**: School doesn't exist
- **500 Internal Server Error**: Data fetch or processing failed
- **Details**: Error messages are included in response body

Example error response:
```json
{
  "detail": "Failed to fetch Google Sheets data"
}
```

## Performance Considerations

- **Async Operations**: Uses async/await for HTTP requests to Google Sheets
- **Caching**: Consider implementing caching layer for frequently accessed reports
- **Rate Limiting**: Google Sheets API has rate limits; consider adding request throttling
- **Timeout**: Default 30-second timeout for Google Sheets requests

## Development

### Adding a New Endpoint

1. Define model in `app/models.py`
2. Create route in `app/routes/api.py`
3. Use services from `app/services/` for business logic
4. Document endpoint with docstring and example

### Testing

Run with example Google Sheet:
```bash
curl http://localhost:8000/api/schools/auezov/report
```

View interactive API docs at `http://localhost:8000/docs`

## Production Deployment

### Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py .

CMD ["python", "run.py"]
```

### Environment Variables
- `APP_NAME`: Application name
- `DEBUG`: Debug mode (false for production)
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)

### CORS Settings
Currently allows all origins. For production, update `app/main.py`:
```python
allow_origins=["https://yourdomain.com"]
```

## Troubleshooting

### "Failed to fetch sheet"
- Verify Google Sheet is public and ID is correct
- Check GID (Sheet ID) matches the actual sheet
- Verify internet connection

### "School not found"
- Ensure school_id matches configured school ID
- Check `schools.json` file exists and is valid

### "Failed to parse number"
- Verify number format: space separators, comma decimals
- Check there are no extra characters or formatting

## License

Internal use only

## Support

For issues or questions, contact the development team.
