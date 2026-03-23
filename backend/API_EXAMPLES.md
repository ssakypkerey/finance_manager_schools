# API Usage Examples

## Quick Start

### 1. Start the server
```bash
cd backend
python run.py
```

The API will be available at `http://localhost:8000`

### 2. Access API Documentation
Open in browser: `http://localhost:8000/docs`

## cURL Examples

### Health Check
```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "service": "School Finance Dashboard"
}
```

### List Schools
```bash
curl http://localhost:8000/api/schools
```

Response:
```json
[
  {
    "id": "auezov",
    "name": "Auezov School",
    "spreadsheet_id": "1NXZDe1Sb3ScofJUncnWLd-kYXmpm9bMSr_W9BeQy7Vo"
  }
]
```

### Get Full School Report
```bash
curl http://localhost:8000/api/schools/auezov/report
```

Response includes:
- P&L statement (plan vs fact with deviations)
- Monthly KPI metrics
- Summary (total revenue, profit, margins, KPI compliance)
- Recommendations (top 3 problem areas with actions)
- Action plan (prioritized items for management)

### Get P&L Data Only
```bash
curl http://localhost:8000/api/schools/auezov/pnl
```

Response:
```json
{
  "school_id": "auezov",
  "school_name": "Auezov School",
  "months": ["Aug 2025", "Sep 2025", ...],
  "rows": [
    {
      "label": "ВЫРУЧКА",
      "plan_values": [10000000, ...],
      "fact_values": [9500000, ...],
      "deviation": [-500000, ...],
      "deviation_pct": [-5.0, ...]
    },
    ...
  ]
}
```

### Get Owner Dashboard
```bash
curl http://localhost:8000/api/owner/dashboard
```

Response:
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

### Add New School
```bash
curl -X POST http://localhost:8000/api/schools \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New School",
    "spreadsheet_id": "YOUR_SHEET_ID",
    "plan_gid": 503847709,
    "fact_gid": 9587694,
    "extract_gid": 1166879238
  }'
```

Response:
```json
{
  "id": "new_school",
  "name": "New School",
  "status": "created"
}
```

## Python Examples

### Using requests library
```python
import requests

base_url = "http://localhost:8000/api"

# List schools
response = requests.get(f"{base_url}/schools")
schools = response.json()
print(schools)

# Get report for specific school
response = requests.get(f"{base_url}/schools/auezov/report")
report = response.json()

# Print summary
print(f"School: {report['school_name']}")
print(f"Period: {report['period']}")
print(f"Total Revenue: {report['summary']['total_revenue']:,.0f}")
print(f"Net Profit: {report['summary']['total_net_profit']:,.0f}")
print(f"KPI Compliance: {report['summary']['kpi_compliance_pct']:.1f}%")

# Print recommendations
print("\nRecommendations:")
for rec in report['recommendations']:
    print(rec)

# Print action plan
print("\nAction Plan:")
for action in report['action_plan']:
    print(f"[P{action['priority']}] {action['action']}")
    print(f"    Responsible: {action['responsible']}")
    print(f"    Deadline: {action['deadline']}")

# Get owner dashboard
response = requests.get(f"{base_url}/owner/dashboard")
dashboard = response.json()

print(f"\nTotal Revenue (all schools): {dashboard['total_revenue']:,.0f}")
print(f"Average KPI Compliance: {dashboard['average_kpi_compliance']:.1f}%")
if dashboard['critical_issues']:
    print("\nCritical Issues:")
    for issue in dashboard['critical_issues']:
        print(f"  - {issue}")
```

### Using httpx (async)
```python
import httpx
import asyncio

async def get_school_report():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8000/api/schools/auezov/report"
        )
        report = response.json()

        print(f"School: {report['school_name']}")
        print(f"Months: {', '.join(report['months'][:3])}...")

        # Print KPI data
        print("\nMonthly KPI:")
        for kpi in report['kpi_data'][:3]:
            status = "✓" if kpi['kpi_met'] else "✗"
            print(f"  {status} {kpi['month']}: "
                  f"{kpi['ebitda_no_rent_pct']:.1f}% EBITDA margin")

asyncio.run(get_school_report())
```

## Response Structure Examples

### Full School Report Response
```json
{
  "school_id": "auezov",
  "school_name": "Auezov School",
  "period": "Aug 2025 - Jul 2026",
  "months": [
    "Aug 2025",
    "Sep 2025",
    "Oct 2025",
    "Nov 2025",
    "Dec 2025",
    "Jan 2026",
    "Feb 2026",
    "Mar 2026",
    "Apr 2026",
    "May 2026",
    "Jun 2026",
    "Jul 2026"
  ],
  "pnl_rows": [
    {
      "label": "ВЫРУЧКА",
      "plan_values": [10000000.0, 11000000.0, ...],
      "fact_values": [9500000.0, 10800000.0, ...],
      "deviation": [-500000.0, -200000.0, ...],
      "deviation_pct": [-5.0, -1.8, ...]
    },
    {
      "label": "Количество учеников",
      "plan_values": [200.0, 210.0, ...],
      "fact_values": [190.0, 208.0, ...],
      "deviation": [-10.0, -2.0, ...],
      "deviation_pct": [-5.0, -0.95, ...]
    },
    {
      "label": "ЧИСТАЯ ПРИБЫЛЬ",
      "plan_values": [500000.0, 550000.0, ...],
      "fact_values": [450000.0, 520000.0, ...],
      "deviation": [-50000.0, -30000.0, ...],
      "deviation_pct": [-10.0, -5.45, ...]
    }
  ],
  "kpi_data": [
    {
      "month": "Aug 2025",
      "revenue": 9500000.0,
      "ebitda": 2500000.0,
      "ebitda_no_rent": 9500000.0,
      "ebitda_no_rent_pct": 32.1,
      "kpi_met": true,
      "issues": null
    },
    {
      "month": "Sep 2025",
      "revenue": 10800000.0,
      "ebitda": 2800000.0,
      "ebitda_no_rent": 9800000.0,
      "ebitda_no_rent_pct": 28.5,
      "kpi_met": false,
      "issues": [
        "EBITDA без учета ренты ниже целевого на 1.5%"
      ]
    }
  ],
  "summary": {
    "total_revenue": 130000000.0,
    "total_net_profit": 5800000.0,
    "average_net_margin": 4.46,
    "kpi_compliance_pct": 83.3,
    "months_analyzed": 12
  },
  "recommendations": [
    "• Снижение количества учеников на 8.5% в августе",
    "  Действие: Пересмотреть программу удержания учеников и качество образования",
    "• Доход от оплаты родителей ниже плана на 12.5% в сентябре",
    "  Действие: Увеличить маркетинговые усилия и проверить сбор платежей",
    "• EBITDA без ренты не достигает целевого уровня 30% на 2.1% в 2 месяцах",
    "  Действие: Разработать план по повышению маржинальности и снижению постоянных расходов"
  ],
  "action_plan": [
    {
      "priority": 1,
      "action": "Провести срочный аудит операционных расходов",
      "responsible": "Директор",
      "deadline": "немедленно",
      "expected_impact": "Выявление и контроль непредвиденных расходов"
    },
    {
      "priority": 2,
      "action": "Пересмотреть и оптимизировать штатное расписание",
      "responsible": "HR менеджер",
      "deadline": "в течение 2 недель",
      "expected_impact": "Снижение ФОТ на 5-10%"
    },
    {
      "priority": 3,
      "action": "Увеличить маркетинговые усилия для привлечения новых учеников",
      "responsible": "Менеджер маркетинга",
      "deadline": "в течение 1 месяца",
      "expected_impact": "Прирост выручки на 10-15%"
    }
  ],
  "last_updated": "2026-03-23T10:30:45.123456"
}
```

## Integration with Frontend

### React Example
```typescript
// Fetch school report
async function getSchoolReport(schoolId: string) {
  const response = await fetch(`/api/schools/${schoolId}/report`);
  const report = await response.json();
  return report;
}

// Use in component
useEffect(() => {
  getSchoolReport('auezov').then(report => {
    setSchoolData(report);
    // Update charts, tables, etc.
  });
}, []);
```

### Error Handling
```typescript
async function getSchoolReport(schoolId: string) {
  try {
    const response = await fetch(`/api/schools/${schoolId}/report`);
    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch report:', error);
    throw error;
  }
}
```

## Performance Tips

1. **Cache reports**: Cache the report response for 5-10 minutes
2. **Lazy load**: Load P&L data separately from KPI data
3. **Pagination**: For multiple schools, paginate the owner dashboard
4. **Async loading**: Use async/await to prevent blocking UI

## Testing with Swagger/OpenAPI

1. Start the server: `python run.py`
2. Open browser: `http://localhost:8000/docs`
3. Use "Try it out" button on any endpoint
4. Enter parameters and see live responses

## Debugging

### Enable verbose logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Monitor network requests
- Browser DevTools → Network tab
- Watch for Google Sheets API requests
- Check response times and data sizes

### Test with mock data
Update `app/services/extract.py` to return test data instead of fetching from Google Sheets for development.

## Rate Limits

Google Sheets API has rate limits. For production:
- Implement response caching
- Add request throttling
- Consider batch processing for multiple schools
