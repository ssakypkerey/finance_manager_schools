#!/usr/bin/env python
"""
Test script for School Finance Dashboard API

Usage:
    python test_api.py                          # Test all endpoints
    python test_api.py --host http://api.example.com --port 8000
"""

import httpx
import json
import argparse
import asyncio
from typing import Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"

    async def test_health(self) -> bool:
        """Test health endpoint"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}/health")
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"✓ Health check passed: {data['status']}")
                    return True
                else:
                    logger.error(f"✗ Health check failed: {response.status_code}")
                    return False
        except Exception as e:
            logger.error(f"✗ Health check error: {e}")
            return False

    async def test_list_schools(self) -> Dict[str, Any] | None:
        """Test listing schools"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.api_url}/schools")
                if response.status_code == 200:
                    schools = response.json()
                    logger.info(f"✓ Found {len(schools)} school(s)")
                    for school in schools:
                        logger.info(f"  - {school['name']} (ID: {school['id']})")
                    return schools
                else:
                    logger.error(f"✗ Failed to list schools: {response.status_code}")
                    return None
        except Exception as e:
            logger.error(f"✗ Error listing schools: {e}")
            return None

    async def test_get_report(self, school_id: str) -> Dict[str, Any] | None:
        """Test getting school report"""
        try:
            logger.info(f"\nFetching report for school: {school_id}...")
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.get(
                    f"{self.api_url}/schools/{school_id}/report"
                )
                if response.status_code == 200:
                    report = response.json()
                    logger.info(f"✓ Report retrieved successfully")

                    # Print summary
                    summary = report.get("summary", {})
                    logger.info(f"\n  School: {report['school_name']}")
                    logger.info(f"  Period: {report['period']}")
                    logger.info(
                        f"  Total Revenue: {summary.get('total_revenue', 0):,.0f}"
                    )
                    logger.info(
                        f"  Total Net Profit: {summary.get('total_net_profit', 0):,.0f}"
                    )
                    logger.info(
                        f"  Net Margin: {summary.get('average_net_margin', 0):.2f}%"
                    )
                    logger.info(
                        f"  KPI Compliance: {summary.get('kpi_compliance_pct', 0):.1f}%"
                    )

                    # Print recommendations
                    recommendations = report.get("recommendations", [])
                    if recommendations:
                        logger.info(f"\n  Recommendations ({len(recommendations)}):")
                        for i, rec in enumerate(recommendations[:3], 1):
                            logger.info(f"    {i}. {rec[:80]}...")

                    # Print action plan
                    actions = report.get("action_plan", [])
                    if actions:
                        logger.info(f"\n  Action Plan ({len(actions)} items):")
                        for action in actions[:2]:
                            logger.info(
                                f"    P{action['priority']}: {action['action']}"
                            )

                    return report
                else:
                    logger.error(
                        f"✗ Failed to get report: {response.status_code}"
                    )
                    logger.error(f"  Response: {response.text[:200]}")
                    return None
        except httpx.TimeoutException:
            logger.error(f"✗ Request timeout while fetching report")
            return None
        except Exception as e:
            logger.error(f"✗ Error getting report: {e}")
            return None

    async def test_get_pnl(self, school_id: str) -> Dict[str, Any] | None:
        """Test getting P&L data"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_url}/schools/{school_id}/pnl"
                )
                if response.status_code == 200:
                    data = response.json()
                    rows = data.get("rows", [])
                    months = data.get("months", [])
                    logger.info(
                        f"✓ P&L data retrieved: {len(rows)} rows, {len(months)} months"
                    )

                    # Show sample rows
                    logger.info(f"\n  Sample P&L Rows:")
                    for row in rows[:3]:
                        label = row["label"]
                        plan_avg = (
                            sum(row["plan_values"]) / len(row["plan_values"])
                            if row["plan_values"]
                            else 0
                        )
                        fact_avg = (
                            sum(row["fact_values"]) / len(row["fact_values"])
                            if row["fact_values"]
                            else 0
                        )
                        dev_avg = fact_avg - plan_avg
                        logger.info(
                            f"    {label}: Plan avg={plan_avg:,.0f}, "
                            f"Fact avg={fact_avg:,.0f}, Dev={dev_avg:,.0f}"
                        )

                    return data
                else:
                    logger.error(f"✗ Failed to get P&L: {response.status_code}")
                    return None
        except Exception as e:
            logger.error(f"✗ Error getting P&L: {e}")
            return None

    async def test_owner_dashboard(self) -> Dict[str, Any] | None:
        """Test getting owner dashboard"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.get(f"{self.api_url}/owner/dashboard")
                if response.status_code == 200:
                    dashboard = response.json()
                    logger.info(f"✓ Owner dashboard retrieved")

                    logger.info(f"\n  Overall Summary:")
                    logger.info(
                        f"    Total Revenue: {dashboard.get('total_revenue', 0):,.0f}"
                    )
                    logger.info(
                        f"    Total EBITDA: {dashboard.get('total_ebitda', 0):,.0f}"
                    )
                    logger.info(
                        f"    Avg KPI Compliance: {dashboard.get('average_kpi_compliance', 0):.1f}%"
                    )

                    schools = dashboard.get("schools", [])
                    if schools:
                        logger.info(f"\n  Schools ({len(schools)}):")
                        for school in schools:
                            logger.info(
                                f"    - {school['name']}: "
                                f"Revenue={school['revenue']:,.0f}, "
                                f"EBITDA={school['ebitda']:,.0f}"
                            )

                    return dashboard
                else:
                    logger.error(
                        f"✗ Failed to get dashboard: {response.status_code}"
                    )
                    return None
        except httpx.TimeoutException:
            logger.error(f"✗ Request timeout while fetching dashboard")
            return None
        except Exception as e:
            logger.error(f"✗ Error getting dashboard: {e}")
            return None

    async def run_all_tests(self):
        """Run all tests"""
        logger.info("=" * 60)
        logger.info("School Finance Dashboard API Test Suite")
        logger.info("=" * 60)

        # Test health
        logger.info("\n[1/5] Testing health check...")
        if not await self.test_health():
            logger.error("\nCannot reach API. Make sure server is running:")
            logger.error(f"  python run.py")
            return

        # List schools
        logger.info("\n[2/5] Testing list schools...")
        schools = await self.test_list_schools()
        if not schools:
            logger.error("\nNo schools found. Add default school first.")
            return

        school_id = schools[0]["id"]

        # Get report
        logger.info("\n[3/5] Testing school report...")
        report = await self.test_get_report(school_id)
        if not report:
            logger.error("\nFailed to retrieve report. Check:")
            logger.error("  - Google Sheet is public")
            logger.error("  - Sheet ID and GIDs are correct")
            logger.error("  - Network connection is working")

        # Get P&L
        logger.info("\n[4/5] Testing P&L data...")
        pnl = await self.test_get_pnl(school_id)

        # Get dashboard
        logger.info("\n[5/5] Testing owner dashboard...")
        dashboard = await self.test_owner_dashboard()

        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("Test Summary")
        logger.info("=" * 60)
        logger.info("✓ Health check: OK")
        logger.info(f"✓ List schools: {len(schools)} found")
        logger.info(f"{'✓' if report else '✗'} School report: {'OK' if report else 'FAILED'}")
        logger.info(f"{'✓' if pnl else '✗'} P&L data: {'OK' if pnl else 'FAILED'}")
        logger.info(
            f"{'✓' if dashboard else '✗'} Owner dashboard: {'OK' if dashboard else 'FAILED'}"
        )
        logger.info("=" * 60)


async def main():
    parser = argparse.ArgumentParser(description="Test School Finance Dashboard API")
    parser.add_argument(
        "--host",
        default="http://localhost",
        help="API host (default: http://localhost)",
    )
    parser.add_argument("--port", type=int, default=8000, help="API port (default: 8000)")
    parser.add_argument(
        "--school-id",
        help="Test specific school instead of running all tests",
    )

    args = parser.parse_args()
    base_url = f"{args.host}:{args.port}"

    tester = APITester(base_url)

    if args.school_id:
        logger.info(f"Testing school: {args.school_id}")
        await tester.test_get_report(args.school_id)
    else:
        await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
