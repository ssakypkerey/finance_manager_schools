import logging
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any

from app.models import SchoolConfig, SchoolReport, OwnerDashboard, PnLRow
from app.services.extract import GoogleSheetsExtractor
from app.services.analysis import AnalysisService
from app.config import (
    get_school_by_id,
    add_school,
    get_all_schools,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["schools"])
extractor = GoogleSheetsExtractor()


@router.get("/schools", response_model=List[Dict[str, Any]])
async def list_schools() -> List[Dict[str, Any]]:
    """Get list of configured schools"""
    try:
        schools = get_all_schools()
        return [
            {
                "id": school.id,
                "name": school.name,
                "spreadsheet_id": school.spreadsheet_id,
            }
            for school in schools
        ]
    except Exception as e:
        logger.error(f"Failed to list schools: {e}")
        raise HTTPException(status_code=500, detail="Failed to list schools")


@router.post("/schools", response_model=Dict[str, str])
async def create_school(
    name: str = Body(...),
    spreadsheet_id: str = Body(...),
    plan_gid: int = Body(...),
    fact_gid: int = Body(...),
    extract_gid: int = Body(...),
) -> Dict[str, str]:
    """
    Add new school configuration

    Args:
        name: School name
        spreadsheet_id: Google Sheets ID
        plan_gid: GID for plan sheet
        fact_gid: GID for fact sheet
        extract_gid: GID for extract sheet

    Returns:
        Created school info
    """
    try:
        school = SchoolConfig(
            id=name.lower().replace(" ", "_"),
            name=name,
            spreadsheet_id=spreadsheet_id,
            plan_gid=plan_gid,
            fact_gid=fact_gid,
            extract_gid=extract_gid,
        )
        add_school(school)
        return {"id": school.id, "name": school.name, "status": "created"}
    except Exception as e:
        logger.error(f"Failed to create school: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/schools/{school_id}/report", response_model=SchoolReport)
async def get_school_report(school_id: str) -> SchoolReport:
    """
    Get full report for school with P&L, KPI, and recommendations

    Args:
        school_id: School ID

    Returns:
        SchoolReport with all data
    """
    try:
        school = get_school_by_id(school_id)
        if not school:
            raise HTTPException(status_code=404, detail="School not found")

        # Fetch data from Google Sheets
        plan_data, fact_data = await extractor.get_school_data(school)

        # Calculate deviations
        pnl_rows = AnalysisService.calculate_deviations(plan_data, fact_data)

        # Calculate KPIs
        kpi_data = AnalysisService.calculate_kpi(fact_data)

        # Generate recommendations and action plan
        recommendations = AnalysisService.generate_recommendations(
            plan_data, fact_data, kpi_data
        )
        action_plan = AnalysisService.generate_action_plan(
            plan_data, fact_data, kpi_data
        )

        # Calculate summary
        months = plan_data.get("months", [])
        fact_data_dict = fact_data.get("data", {})

        # Get totals
        revenue_row = fact_data_dict.get(6, {})  # Row 7: ВЫРУЧКА
        revenue_values = revenue_row.get("values", [0.0] * len(months))
        total_revenue = sum(revenue_values)

        net_profit_row = fact_data_dict.get(75, {})  # Row 76: ЧИСТАЯ ПРИБЫЛЬ
        net_profit_values = net_profit_row.get("values", [0.0] * len(months))
        total_net_profit = sum(net_profit_values)

        kpi_compliance = (
            sum(1 for kpi in kpi_data if kpi.kpi_met) / len(kpi_data) * 100
            if kpi_data
            else 0.0
        )

        summary = {
            "total_revenue": total_revenue,
            "total_net_profit": total_net_profit,
            "average_net_margin": (
                (total_net_profit / total_revenue * 100) if total_revenue > 0 else 0.0
            ),
            "kpi_compliance_pct": kpi_compliance,
            "months_analyzed": len(months),
        }

        return SchoolReport(
            school_id=school.id,
            school_name=school.name,
            period=f"{months[0] if months else ''} - {months[-1] if months else ''}",
            months=months,
            pnl_rows=pnl_rows,
            kpi_data=kpi_data,
            summary=summary,
            recommendations=recommendations,
            action_plan=action_plan,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get report for school {school_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")


@router.get("/schools/{school_id}/pnl")
async def get_school_pnl(school_id: str) -> Dict[str, Any]:
    """
    Get P&L plan vs fact data for school

    Args:
        school_id: School ID

    Returns:
        P&L data with deviations
    """
    try:
        school = get_school_by_id(school_id)
        if not school:
            raise HTTPException(status_code=404, detail="School not found")

        plan_data, fact_data = await extractor.get_school_data(school)
        pnl_rows = AnalysisService.calculate_deviations(plan_data, fact_data)

        return {
            "school_id": school.id,
            "school_name": school.name,
            "months": plan_data.get("months", []),
            "rows": [row.model_dump() for row in pnl_rows],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get P&L for school {school_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get P&L data")


@router.get("/owner/dashboard", response_model=OwnerDashboard)
async def get_owner_dashboard() -> OwnerDashboard:
    """
    Get aggregated dashboard for owner across all schools

    Returns:
        Aggregated summary and critical issues
    """
    try:
        schools = get_all_schools()
        school_summaries = []
        total_revenue = 0.0
        total_ebitda = 0.0
        all_kpi_compliance = []
        critical_issues = []
        all_recommendations = []

        for school in schools:
            try:
                plan_data, fact_data = await extractor.get_school_data(school)
                kpi_data = AnalysisService.calculate_kpi(fact_data)

                # Get revenue
                fact_data_dict = fact_data.get("data", {})
                revenue_row = fact_data_dict.get(6, {})
                revenue_values = revenue_row.get("values", [0.0])
                school_revenue = sum(revenue_values)
                total_revenue += school_revenue

                # Get EBITDA
                ebitda_row = fact_data_dict.get(68, {})
                ebitda_values = ebitda_row.get("values", [0.0])
                school_ebitda = sum(ebitda_values)
                total_ebitda += school_ebitda

                # KPI compliance
                kpi_compliance = (
                    sum(1 for kpi in kpi_data if kpi.kpi_met) / len(kpi_data) * 100
                    if kpi_data
                    else 0.0
                )
                all_kpi_compliance.append(kpi_compliance)

                # Collect critical issues
                failed_kpis = [kpi for kpi in kpi_data if not kpi.kpi_met]
                if failed_kpis:
                    critical_issues.append(
                        f"{school.name}: {len(failed_kpis)} месяцев не достигает KPI"
                    )

                # Get recommendations
                recommendations = AnalysisService.generate_recommendations(
                    plan_data, fact_data, kpi_data
                )
                all_recommendations.extend(recommendations)

                school_summaries.append(
                    {
                        "id": school.id,
                        "name": school.name,
                        "revenue": school_revenue,
                        "ebitda": school_ebitda,
                        "kpi_compliance_pct": kpi_compliance,
                    }
                )
            except Exception as e:
                logger.error(f"Failed to process school {school.id}: {e}")
                critical_issues.append(f"{school.name}: Ошибка при загрузке данных")

        average_kpi_compliance = (
            sum(all_kpi_compliance) / len(all_kpi_compliance)
            if all_kpi_compliance
            else 0.0
        )

        return OwnerDashboard(
            schools=school_summaries,
            total_revenue=total_revenue,
            total_ebitda=total_ebitda,
            average_kpi_compliance=average_kpi_compliance,
            critical_issues=critical_issues,
            overall_recommendations=list(set(all_recommendations))[:5],  # Top 5 unique
        )
    except Exception as e:
        logger.error(f"Failed to generate owner dashboard: {e}")
        raise HTTPException(
            status_code=500, detail="Failed to generate dashboard"
        )
