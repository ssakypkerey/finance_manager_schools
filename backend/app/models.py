from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class SchoolConfig(BaseModel):
    """School configuration for data fetching"""
    id: str
    name: str
    spreadsheet_id: str
    plan_gid: int
    fact_gid: int
    extract_gid: int


class PnLRow(BaseModel):
    """Individual row from P&L statement"""
    label: str
    plan_values: List[float]
    fact_values: List[float]
    deviation: List[float] = Field(default_factory=list)
    deviation_pct: List[float] = Field(default_factory=list)


class MonthlyKPI(BaseModel):
    """Monthly KPI metrics"""
    month: str
    revenue: float
    ebitda: float
    ebitda_no_rent: float
    ebitda_no_rent_pct: float
    kpi_met: bool
    issues: Optional[List[str]] = None


class SchoolReport(BaseModel):
    """Complete school report"""
    school_id: str
    school_name: str
    period: str
    months: List[str]
    pnl_rows: List[PnLRow]
    kpi_data: List[MonthlyKPI]
    summary: Dict[str, Any]
    recommendations: List[str]
    action_plan: List[Dict[str, Any]]
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class OwnerDashboard(BaseModel):
    """Aggregated dashboard for owner"""
    schools: List[Dict[str, Any]]
    total_revenue: float
    total_ebitda: float
    average_kpi_compliance: float
    critical_issues: List[str]
    overall_recommendations: List[str]
    last_updated: datetime = Field(default_factory=datetime.utcnow)
