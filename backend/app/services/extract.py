import httpx
import csv
import io
from typing import Dict, List, Any, Optional
import logging

from app.models import SchoolConfig

logger = logging.getLogger(__name__)

# Key row indices (0-indexed in CSV, after headers)
KEY_ROWS = {
    "breakeven": 2,  # Row 3: ТОЧКА БЕЗУБЫТОЧНОСТИ
    "revenue_total": 6,  # Row 7: ВЫРУЧКА
    "student_count": 7,  # Row 8: Количество учеников
    "avg_check": 8,  # Row 9: Средний чек
    "tuition": 9,  # Row 10: Обучение
    "grade_5": 10,  # Row 11: 5 класс
    "grade_6": 11,  # Row 12: 6 класс
    "grade_7": 12,  # Row 13: 7 класс
    "grade_8": 13,  # Row 14: 8 класс
    "grade_9": 14,  # Row 15: 9 класс
    "grade_10": 15,  # Row 16: 10 класс
    "grade_11": 16,  # Row 17: 11 класс
    "marketing": 17,  # Row 18: Взнос маркетинг
    "government": 19,  # Row 20: Подушевое
    "variable_cogs": 27,  # Row 28: Переменные себестоимость
    "fot_pps": 28,  # Row 29: ФОТ ППС
    "fot_pop": 30,  # Row 31: ФОТ ПОП
    "gross_profit": 44,  # Row 45: ВАЛОВАЯ ПРИБЫЛЬ
    "gross_margin_pct": 45,  # Row 46: Рент по ВП %
    "variable_total": 46,  # Row 47: Переменные общие
    "hsm_fee": 47,  # Row 48: HSM Fee
    "margin": 50,  # Row 51: МАРЖИНАЛЬНАЯ ПРИБЫЛЬ
    "fixed_costs": 52,  # Row 53: Постоянные расходы
    "fot_aup": 53,  # Row 54: ФОТ АУП
    "rent": 58,  # Row 59: Аренда
    "ebitda": 68,  # Row 69: EBITDA
    "rent_margin_pct": 69,  # Row 70: Рент по ОП %
    "total_costs": 74,  # Row 75: ИТОГО РАСХОДЫ
    "net_profit": 75,  # Row 76: ЧИСТАЯ ПРИБЫЛЬ
    "net_margin_pct": 76,  # Row 77: Рент по ЧП %
}


class GoogleSheetsExtractor:
    """Extract data from Google Sheets"""

    def __init__(self):
        self.base_url = "https://docs.google.com/spreadsheets/d"

    async def fetch_sheet_csv(self, spreadsheet_id: str, gid: int) -> str:
        """
        Fetch sheet data as CSV text from public Google Sheet

        Args:
            spreadsheet_id: Google Sheet ID
            gid: Sheet GID (gviz ID)

        Returns:
            CSV text content
        """
        url = f"{self.base_url}/{spreadsheet_id}/gviz/tq?tqx=out:csv&gid={gid}"
        try:
            import os
            proxy_url = os.environ.get("HTTP_PROXY") or os.environ.get("HTTPS_PROXY")
            client_kwargs = {"timeout": 30.0}
            if proxy_url and not proxy_url.startswith("socks"):
                client_kwargs["proxies"] = {"https://": proxy_url, "http://": proxy_url}
            async with httpx.AsyncClient(**client_kwargs) as client:
                response = await client.get(url)
                response.raise_for_status()
                return response.text
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch sheet {spreadsheet_id}/{gid}: {e}")
            raise

    @staticmethod
    def parse_number(text: str) -> float:
        """
        Parse Russian number format: "77 808 586" (space separator) or "12,5" (comma decimal)

        Args:
            text: String number

        Returns:
            Float value
        """
        if not text or not text.strip():
            return 0.0

        text = text.strip()
        # Handle percentages - remove % sign
        if "%" in text:
            text = text.replace("%", "").strip()

        # Replace space thousands separator with nothing
        text = text.replace(" ", "")
        # Replace comma decimal separator with period
        text = text.replace(",", ".")

        try:
            return float(text)
        except ValueError:
            logger.warning(f"Could not parse number: {text}")
            return 0.0

    @staticmethod
    def parse_pnl_data(csv_text: str) -> Dict[str, Any]:
        """
        Parse P&L CSV data

        Structure:
        - Row 1: Years (2025, 2025, ..., 2026, 2026)
        - Row 2: Months (8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7)
        - Columns A,B,C: Labels
        - Columns D-O: 12 months of data

        Args:
            csv_text: Raw CSV text

        Returns:
            Dict with months, years, and row data
        """
        reader = csv.reader(io.StringIO(csv_text))
        rows = list(reader)

        if len(rows) < 3:
            logger.error("CSV has insufficient rows")
            return {}

        # Extract year and month from first two rows
        years = [int(v) for v in rows[0][3:15] if v.strip()]  # Columns D-O
        months = [int(v) for v in rows[1][3:15] if v.strip()]  # Columns D-O

        # Build month strings (e.g., "Aug 2025", "Sep 2025", etc.)
        month_names = [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]

        months_str = []
        for month_num, year in zip(months, years):
            months_str.append(f"{month_names[month_num - 1]} {year}")

        # Extract data rows
        data = {}
        for row_idx in range(2, len(rows)):
            row = rows[row_idx]
            # Get label from columns A, B, or C
            label = (
                row[0]
                if len(row) > 0 and row[0].strip()
                else (row[1] if len(row) > 1 and row[1].strip() else "")
            )

            if not label:
                continue

            # Extract values from columns D-O (indices 3-14)
            values = []
            for col_idx in range(3, 15):
                if col_idx < len(row):
                    values.append(GoogleSheetsExtractor.parse_number(row[col_idx]))
                else:
                    values.append(0.0)

            data[row_idx] = {"label": label, "values": values}

        return {"months": months_str, "years": years, "data": data}

    async def get_school_data(
        self, school_config: SchoolConfig
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Get plan and fact data for school

        Args:
            school_config: School configuration

        Returns:
            Tuple of (plan_data, fact_data) dicts
        """
        try:
            plan_csv = await self.fetch_sheet_csv(
                school_config.spreadsheet_id, school_config.plan_gid
            )
            fact_csv = await self.fetch_sheet_csv(
                school_config.spreadsheet_id, school_config.fact_gid
            )

            plan_data = self.parse_pnl_data(plan_csv)
            fact_data = self.parse_pnl_data(fact_csv)

            return plan_data, fact_data
        except Exception as e:
            logger.error(f"Failed to get school data for {school_config.name}: {e}")
            raise
