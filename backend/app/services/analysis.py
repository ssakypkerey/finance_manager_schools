import logging
from typing import Dict, List, Any, Tuple
from app.models import PnLRow, MonthlyKPI

logger = logging.getLogger(__name__)

# Key row indices for accessing data
KEY_ROWS = {
    "revenue_total": 6,  # Row 7: ВЫРУЧКА
    "student_count": 7,  # Row 8: Количество учеников
    "avg_check": 8,  # Row 9: Средний чек
    "tuition": 9,  # Row 10: Обучение
    "government": 19,  # Row 20: Подушевое
    "gross_profit": 44,  # Row 45: ВАЛОВАЯ ПРИБЫЛЬ
    "margin": 50,  # Row 51: МАРЖИНАЛЬНАЯ ПРИБЫЛЬ
    "fixed_costs": 52,  # Row 53: Постоянные расходы
    "rent": 58,  # Row 59: Аренда
    "ebitda": 68,  # Row 69: EBITDA
    "net_profit": 75,  # Row 76: ЧИСТАЯ ПРИБЫЛЬ
}


class AnalysisService:
    """Analyze P&L and calculate KPIs"""

    @staticmethod
    def calculate_deviations(
        plan: Dict[str, Any], fact: Dict[str, Any]
    ) -> List[PnLRow]:
        """
        Calculate deviations between plan and fact for each row

        Args:
            plan: Plan data dict
            fact: Fact data dict

        Returns:
            List of PnLRow objects with deviations
        """
        rows = []
        plan_data = plan.get("data", {})
        fact_data = fact.get("data", {})
        months = plan.get("months", [])

        # Process all rows that exist in either plan or fact
        all_row_indices = set(plan_data.keys()) | set(fact_data.keys())

        for row_idx in sorted(all_row_indices):
            plan_row = plan_data.get(row_idx, {})
            fact_row = fact_data.get(row_idx, {})

            label = plan_row.get("label", fact_row.get("label", ""))
            plan_values = plan_row.get("values", [0.0] * len(months))
            fact_values = fact_row.get("values", [0.0] * len(months))

            # Calculate absolute and percentage deviations
            deviation = []
            deviation_pct = []

            for p, f in zip(plan_values, fact_values):
                dev = f - p
                deviation.append(dev)

                # Calculate percentage deviation (avoid division by zero)
                if p != 0:
                    dev_pct = (dev / abs(p)) * 100
                    deviation_pct.append(dev_pct)
                else:
                    deviation_pct.append(0.0 if dev == 0 else 100.0)

            rows.append(
                PnLRow(
                    label=label,
                    plan_values=plan_values,
                    fact_values=fact_values,
                    deviation=deviation,
                    deviation_pct=deviation_pct,
                )
            )

        return rows

    @staticmethod
    def calculate_kpi(
        fact: Dict[str, Any], rent: float = 7000000
    ) -> List[MonthlyKPI]:
        """
        Calculate monthly KPIs

        Key KPI: EBITDA without rent must be > 30% of revenue

        Args:
            fact: Fact data dict
            rent: Monthly rent amount (default 7M)

        Returns:
            List of MonthlyKPI objects
        """
        kpis = []
        months = fact.get("months", [])
        data = fact.get("data", {})

        # Get row values
        revenue_row = data.get(KEY_ROWS["revenue_total"], {})
        ebitda_row = data.get(KEY_ROWS["ebitda"], {})

        revenue_values = revenue_row.get("values", [0.0] * len(months))
        ebitda_values = ebitda_row.get("values", [0.0] * len(months))

        for idx, month in enumerate(months):
            if idx < len(revenue_values) and idx < len(ebitda_values):
                revenue = revenue_values[idx]
                ebitda = ebitda_values[idx]

                # EBITDA without rent
                ebitda_no_rent = ebitda + rent

                # Calculate percentage
                ebitda_no_rent_pct = (
                    (ebitda_no_rent / revenue * 100) if revenue > 0 else 0.0
                )

                # KPI is met if EBITDA without rent > 30% of revenue
                kpi_met = ebitda_no_rent_pct > 30

                issues = []
                if not kpi_met:
                    shortfall_pct = 30 - ebitda_no_rent_pct
                    issues.append(
                        f"EBITDA без учета ренты ниже целевого на {shortfall_pct:.1f}%"
                    )

                if revenue == 0:
                    issues.append("Выручка равна нулю")

                kpis.append(
                    MonthlyKPI(
                        month=month,
                        revenue=revenue,
                        ebitda=ebitda,
                        ebitda_no_rent=ebitda_no_rent,
                        ebitda_no_rent_pct=ebitda_no_rent_pct,
                        kpi_met=kpi_met,
                        issues=issues if issues else None,
                    )
                )

        return kpis

    @staticmethod
    def _get_row_values(
        data: Dict[str, Any], row_key: str
    ) -> Tuple[List[float], str]:
        """Helper to get row values by key"""
        row_idx = KEY_ROWS.get(row_key, -1)
        if row_idx in data:
            row = data[row_idx]
            return row.get("values", []), row.get("label", row_key)
        return [], row_key

    @staticmethod
    def generate_recommendations(
        plan: Dict[str, Any], fact: Dict[str, Any], kpi_data: List[MonthlyKPI]
    ) -> List[str]:
        """
        Generate specific recommendations based on plan vs fact analysis

        Identifies top 3 problem areas and suggests actions
        Considers: student attrition, cost overruns, revenue gaps, delayed government funding

        Args:
            plan: Plan data
            fact: Fact data
            kpi_data: KPI data

        Returns:
            List of recommendations in Russian
        """
        recommendations = []
        plan_data = plan.get("data", {})
        fact_data = fact.get("data", {})

        # Analyze revenue components
        student_count_fact, _ = AnalysisService._get_row_values(
            fact_data, "student_count"
        )
        student_count_plan, _ = AnalysisService._get_row_values(
            plan_data, "student_count"
        )
        tuition_fact, _ = AnalysisService._get_row_values(fact_data, "tuition")
        tuition_plan, _ = AnalysisService._get_row_values(plan_data, "tuition")
        govt_fact, _ = AnalysisService._get_row_values(fact_data, "government")
        govt_plan, _ = AnalysisService._get_row_values(plan_data, "government")
        revenue_fact, _ = AnalysisService._get_row_values(fact_data, "revenue_total")
        revenue_plan, _ = AnalysisService._get_row_values(plan_data, "revenue_total")

        problems = []

        # Check for student attrition
        if student_count_fact and student_count_plan:
            for idx in range(len(student_count_fact)):
                if idx < len(student_count_plan):
                    count_diff = (
                        student_count_fact[idx] - student_count_plan[idx]
                    ) / max(student_count_plan[idx], 1)
                    if count_diff < -0.1:  # More than 10% attrition
                        problems.append(
                            {
                                "type": "attrition",
                                "severity": abs(count_diff),
                                "description": f"Снижение количества учеников на {abs(count_diff)*100:.1f}% в {idx+1}-м месяце",
                                "action": "Пересмотреть программу удержания учеников и качество образования",
                            }
                        )

        # Check for tuition revenue shortfall
        if tuition_fact and tuition_plan:
            for idx in range(len(tuition_fact)):
                if idx < len(tuition_plan) and tuition_plan[idx] > 0:
                    shortfall = (tuition_fact[idx] - tuition_plan[idx]) / tuition_plan[
                        idx
                    ]
                    if shortfall < -0.15:  # More than 15% shortfall
                        problems.append(
                            {
                                "type": "tuition_shortfall",
                                "severity": abs(shortfall),
                                "description": f"Доход от оплаты родителей ниже плана на {abs(shortfall)*100:.1f}% в {idx+1}-м месяце",
                                "action": "Увеличить маркетинговые усилия и проверить сбор платежей",
                            }
                        )

        # Check for government funding delays
        if govt_fact and govt_plan:
            for idx in range(len(govt_fact)):
                if idx < len(govt_plan) and govt_plan[idx] > 0:
                    shortfall = (govt_fact[idx] - govt_plan[idx]) / govt_plan[idx]
                    if shortfall < -0.2:  # More than 20% shortfall
                        problems.append(
                            {
                                "type": "govt_funding",
                                "severity": abs(shortfall),
                                "description": f"Государственное финансирование отстает от плана на {abs(shortfall)*100:.1f}% в {idx+1}-м месяце",
                                "action": "Связаться с органами образования для уточнения сроков поступления средств",
                            }
                        )

        # Check for cost overruns
        margin_fact, _ = AnalysisService._get_row_values(fact_data, "margin")
        margin_plan, _ = AnalysisService._get_row_values(plan_data, "margin")

        if margin_fact and margin_plan:
            for idx in range(len(margin_fact)):
                if (
                    idx < len(margin_plan)
                    and idx < len(revenue_fact)
                    and idx < len(revenue_plan)
                    and revenue_plan[idx] > 0
                ):
                    margin_diff = (margin_fact[idx] - margin_plan[idx]) / revenue_plan[
                        idx
                    ]
                    if margin_diff < -0.1:  # More than 10% margin shortfall
                        problems.append(
                            {
                                "type": "cost_overrun",
                                "severity": abs(margin_diff),
                                "description": f"Маржинальная прибыль ниже плана на {abs(margin_diff)*100:.1f}% в {idx+1}-м месяце",
                                "action": "Провести аудит расходов и пересмотреть статьи переменных затрат",
                            }
                        )

        # Check KPI compliance
        failed_kpis = [kpi for kpi in kpi_data if not kpi.kpi_met]
        if failed_kpis:
            avg_shortfall = sum(30 - kpi.ebitda_no_rent_pct for kpi in failed_kpis) / len(
                failed_kpis
            )
            problems.append(
                {
                    "type": "kpi_failure",
                    "severity": avg_shortfall / 30,
                    "description": f"EBITDA без ренты не достигает целевого уровня 30% на {avg_shortfall:.1f}% в {len(failed_kpis)} месяцах",
                    "action": "Разработать план по повышению маржинальности и снижению постоянных расходов",
                }
            )

        # Sort by severity and take top 3
        problems.sort(key=lambda x: x["severity"], reverse=True)
        top_problems = problems[:3]

        for problem in top_problems:
            recommendations.append(f"• {problem['description']}")
            recommendations.append(f"  Действие: {problem['action']}")

        if not recommendations:
            recommendations.append("• Финансовые показатели в соответствии с планом")

        return recommendations

    @staticmethod
    def generate_action_plan(
        plan: Dict[str, Any], fact: Dict[str, Any], kpi_data: List[MonthlyKPI]
    ) -> List[Dict[str, Any]]:
        """
        Generate prioritized action plan

        Args:
            plan: Plan data
            fact: Fact data
            kpi_data: KPI data

        Returns:
            List of action items with priority, deadline, responsible party
        """
        actions = []
        failed_kpis = [kpi for kpi in kpi_data if not kpi.kpi_met]

        if failed_kpis:
            actions.append(
                {
                    "priority": 1,
                    "action": "Провести срочный аудит операционных расходов",
                    "responsible": "Директор",
                    "deadline": "немедленно",
                    "expected_impact": "Выявление и контроль непредвиденных расходов",
                }
            )

            actions.append(
                {
                    "priority": 2,
                    "action": "Пересмотреть и оптимизировать штатное расписание",
                    "responsible": "HR менеджер",
                    "deadline": "в течение 2 недель",
                    "expected_impact": "Снижение ФОТ на 5-10%",
                }
            )

            actions.append(
                {
                    "priority": 3,
                    "action": "Увеличить маркетинговые усилия для привлечения новых учеников",
                    "responsible": "Менеджер маркетинга",
                    "deadline": "в течение 1 месяца",
                    "expected_impact": "Прирост выручки на 10-15%",
                }
            )

        # Check revenue gaps
        revenue_fact, _ = AnalysisService._get_row_values(
            fact.get("data", {}), "revenue_total"
        )
        revenue_plan, _ = AnalysisService._get_row_values(
            plan.get("data", {}), "revenue_total"
        )

        if revenue_fact and revenue_plan:
            for idx in range(len(revenue_fact)):
                if (
                    idx < len(revenue_plan)
                    and revenue_plan[idx] > 0
                    and revenue_fact[idx] < revenue_plan[idx] * 0.9
                ):
                    actions.append(
                        {
                            "priority": 2,
                            "action": f"Анализ причин недополучения выручки в месяце {idx+1}",
                            "responsible": "Финансовый директор",
                            "deadline": "в течение 3 дней",
                            "expected_impact": "Выявление и устранение препятствий к достижению плана",
                        }
                    )
                    break

        if not actions:
            actions.append(
                {
                    "priority": 1,
                    "action": "Продолжить мониторинг финансовых показателей",
                    "responsible": "Бухгалтер",
                    "deadline": "еженедельно",
                    "expected_impact": "Своевременное выявление отклонений",
                }
            )

        return actions
