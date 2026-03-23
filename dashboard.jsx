import { useState } from "react";
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from "recharts";

// ── Data ──────────────────────────────────────────────────────────────────
const SCHOOLS = [
  { id: "auezov", name: "Ауезов" },
  { id: "zhiguli", name: "Жигули" },
  { id: "atyrau", name: "Атырау" },
];

const REPORT = {
  school_id: "auezov",
  school_name: "Ауезов",
  period: "Авг 2025 — Фев 2026",
  months: ["Авг 25", "Сен 25", "Окт 25", "Ноя 25", "Дек 25", "Янв 26", "Фев 26"],
  pnl: {
    revenue:     { label: "ВЫРУЧКА",       plan: [58900000,85599541,92000000,88500000,95000000,98000000,97443679], fact: [56200000,82100000,89000000,84500000,90000000,93000000,92442221] },
    tuition:     { label: "Обучение",      plan: [45000000,65000000,70000000,67000000,72000000,75000000,74000000], fact: [42000000,61000000,66000000,63000000,68000000,70000000,69000000] },
    government:  { label: "Подушевое",     plan: [13900000,20599541,22000000,21500000,23000000,23000000,23443679], fact: [14200000,21100000,23000000,21500000,22000000,23000000,23442221] },
    gross_profit:{ label: "ВАЛ. ПРИБЫЛЬ", plan: [35000000,51000000,55000000,52000000,57000000,59000000,58000000], fact: [32500000,48000000,52000000,49000000,53000000,55000000,54000000] },
    variable:    { label: "Перем. расходы", plan: [23000000,34000000,37000000,35500000,38000000,39500000,38500000], fact: [23500000,34000000,37000000,35500000,37000000,38000000,38000000] },
    fot_pps:     { label: "ФОТ ППС",      plan: [15000000,22000000,24000000,23000000,25000000,26000000,25500000], fact: [14000000,20500000,22500000,21500000,23500000,24500000,24000000] },
    fot_aup:     { label: "ФОТ АУП",      plan: [8000000,12000000,13000000,12500000,13500000,14000000,13750000], fact: [7500000,11500000,12500000,12000000,13000000,13500000,13250000] },
    fixed:       { label: "Пост. расходы", plan: [27000000,39000000,42000000,40500000,44000000,45500000,45000000], fact: [25000000,36000000,39000000,38000000,41000000,43000000,42000000] },
    rent:        { label: "Аренда",        plan: [7000000,7000000,7000000,7000000,7000000,7000000,7000000], fact: [7000000,7000000,7000000,7000000,7000000,7000000,7000000] },
    ebitda:      { label: "EBITDA",        plan: [19000000,29000000,31000000,29000000,32000000,33000000,32500000], fact: [17500000,26500000,28500000,26500000,29000000,30000000,29500000] },
    net_profit:  { label: "ЧП",           plan: [8000000,12000000,13000000,12000000,14000000,15000000,14500000], fact: [6500000,10000000,11000000,10000000,11500000,12000000,11500000] },
    total_costs: { label: "ИТОГО РАСХОДЫ", plan: [50000000,73000000,79000000,76000000,82000000,85000000,83500000], fact: [48500000,70000000,76000000,73500000,78000000,81000000,80000000] },
  },
  students: {
    plan: [600, 620, 640, 660, 680, 700, 720],
    fact: [580, 598, 615, 625, 640, 655, 670],
  },
  kpi: [
    { month: "Авг 25", revenue: 56200000, ebitda: 17500000, ebitda_no_rent: 24500000, pct: 43.6 },
    { month: "Сен 25", revenue: 82100000, ebitda: 26500000, ebitda_no_rent: 33500000, pct: 40.8 },
    { month: "Окт 25", revenue: 89000000, ebitda: 28500000, ebitda_no_rent: 35500000, pct: 39.9 },
    { month: "Ноя 25", revenue: 84500000, ebitda: 26500000, ebitda_no_rent: 33500000, pct: 39.6 },
    { month: "Дек 25", revenue: 90000000, ebitda: 29000000, ebitda_no_rent: 36000000, pct: 40.0 },
    { month: "Янв 26", revenue: 93000000, ebitda: 30000000, ebitda_no_rent: 37000000, pct: 39.8 },
    { month: "Фев 26", revenue: 92442221, ebitda: 29500000, ebitda_no_rent: 36500000, pct: 39.5 },
  ],
  summary: {
    revenue_plan: 615443220, revenue_fact: 587242221,
    ebitda_plan: 205500000, ebitda_fact: 187000000,
    students: 670, attrition: 50,
    pending_gov: 24886000, avg_kpi: 40.5,
  },
  recommendations: [
    {
      priority: 1, title: "Остановить отток учеников",
      problem: "Потеряно 50 учеников (11% от начала года), что снижает выручку на ~5%",
      actions: ["Провести опрос уходящих семей и выявить причины", "Запустить программу лояльности для текущих родителей", "Усилить академические результаты (олимпиады, ЕНТ подготовка)"],
      target: "Снизить отток до 10 учеников/мес", impact: "+18 млн выручки, +8 млн EBITDA",
    },
    {
      priority: 2, title: "Оптимизировать ФОТ и переменные расходы",
      problem: "ФОТ ППС и переменные расходы растут без пропорционального роста выручки",
      actions: ["Пересмотреть штатное расписание и нагрузку учителей", "Оптимизировать закупки и контракты с поставщиками", "Внедрить KPI-систему для педагогов"],
      target: "Снизить переменные расходы на 3%", impact: "+7.5 млн EBITDA",
    },
    {
      priority: 3, title: "Ускорить получение гос. финансирования",
      problem: "Задолженность от государства ~24.9 млн тенге (подушевое финансирование)",
      actions: ["Подать документы в управление образования", "Еженедельный мониторинг статуса платежа", "Подготовить резервный план cash-flow"],
      target: "Получить 24.9 млн в течение 2 месяцев", impact: "+24.9 млн cash-flow",
    },
  ],
  action_plan: [
    { priority: "high", action: "Анализ причин оттока + программа удержания", deadline: "2026-04-30", responsible: "Директор", impact: "+3% выручка" },
    { priority: "high", action: "Переговоры с поставщиками об условиях закупок", deadline: "2026-05-15", responsible: "Зам. директора", impact: "-2% расходы" },
    { priority: "high", action: "Подать заявку на гос. финансирование", deadline: "2026-04-10", responsible: "Гл. бухгалтер", impact: "+24.9 млн" },
    { priority: "medium", action: "Новая маркетинговая стратегия привлечения", deadline: "2026-05-30", responsible: "Маркетолог", impact: "+2% ученики" },
    { priority: "medium", action: "Система мониторинга расходов и отклонений", deadline: "2026-06-30", responsible: "Фин. менеджер", impact: "Контроль" },
    { priority: "low", action: "Разработка долгосрочной стратегии роста до 10 школ", deadline: "2026-07-31", responsible: "Фаундер", impact: "Масштаб" },
  ],
};

// ── Helpers ────────────────────────────────────────────────────────────
const fmt = (n) => n == null ? "—" : Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");
const fmtM = (n) => n == null ? "—" : (Math.round(n / 1000000 * 10) / 10) + " млн";
const fmtPct = (n) => n == null ? "—" : n.toFixed(1) + "%";
const sum = (arr) => arr.reduce((a, b) => a + b, 0);

// ── Components ────────────────────────────────────────────────────────

function Card({ title, value, sub, delta, good }) {
  return (
    <div className="bg-white rounded-lg p-5 shadow-sm border border-gray-100">
      <div className="text-sm text-gray-500 font-medium mb-1">{title}</div>
      <div className="text-2xl font-bold text-gray-900 mb-1">{value}</div>
      {sub && <div className="text-xs text-gray-400">{sub}</div>}
      {delta !== undefined && (
        <div className={`text-xs font-semibold mt-1 ${good ? "text-emerald-600" : "text-rose-600"}`}>
          {good ? "+" : ""}{fmtPct(delta)} от плана
        </div>
      )}
    </div>
  );
}

function PnLRow({ row, months, highlight }) {
  const dev = row.plan.map((p, i) => row.fact[i] - p);
  const tP = sum(row.plan), tF = sum(row.fact), tD = tF - tP;
  const bg = highlight ? "bg-gray-50 font-semibold" : "";
  return (
    <>
      <tr className={bg}>
        <td className="px-3 py-2 text-sm whitespace-nowrap border-b border-gray-100" rowSpan={3}>{row.label}</td>
        <td className="px-2 py-1 text-xs text-gray-500 border-b border-gray-50">План</td>
        {row.plan.map((v, i) => <td key={i} className="px-2 py-1 text-right text-xs tabular-nums border-b border-gray-50">{fmtM(v)}</td>)}
        <td className="px-2 py-1 text-right text-xs font-semibold tabular-nums border-b border-gray-50">{fmtM(tP)}</td>
      </tr>
      <tr className={bg}>
        <td className="px-2 py-1 text-xs text-gray-500 border-b border-gray-50">Факт</td>
        {row.fact.map((v, i) => <td key={i} className="px-2 py-1 text-right text-xs tabular-nums border-b border-gray-50">{fmtM(v)}</td>)}
        <td className="px-2 py-1 text-right text-xs font-semibold tabular-nums border-b border-gray-50">{fmtM(tF)}</td>
      </tr>
      <tr className={bg}>
        <td className="px-2 py-1 text-xs text-gray-400 border-b border-gray-200">Откл.</td>
        {dev.map((v, i) => (
          <td key={i} className={`px-2 py-1 text-right text-xs tabular-nums border-b border-gray-200 ${v >= 0 ? "text-emerald-600" : "text-rose-600"}`}>
            {v >= 0 ? "+" : ""}{fmtM(v)}
          </td>
        ))}
        <td className={`px-2 py-1 text-right text-xs font-semibold tabular-nums border-b border-gray-200 ${tD >= 0 ? "text-emerald-600" : "text-rose-600"}`}>
          {tD >= 0 ? "+" : ""}{fmtM(tD)}
        </td>
      </tr>
    </>
  );
}

function PnLTable({ pnl, months }) {
  const sections = [
    { key: "revenue", hl: true }, { key: "tuition" }, { key: "government" },
    "sep",
    { key: "gross_profit", hl: true }, { key: "total_costs" }, { key: "variable" },
    { key: "fot_pps" }, { key: "fot_aup" }, { key: "fixed" }, { key: "rent" },
    "sep",
    { key: "ebitda", hl: true }, { key: "net_profit", hl: true },
  ];
  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-x-auto mb-6">
      <table className="w-full border-collapse">
        <thead>
          <tr className="bg-gray-50">
            <th className="px-3 py-3 text-left text-xs font-semibold text-gray-600">Показатель</th>
            <th className="px-2 py-3 text-left text-xs font-semibold text-gray-600"></th>
            {months.map((m, i) => <th key={i} className="px-2 py-3 text-right text-xs font-semibold text-gray-600 whitespace-nowrap">{m}</th>)}
            <th className="px-2 py-3 text-right text-xs font-semibold text-gray-600">Итого</th>
          </tr>
        </thead>
        <tbody>
          {sections.map((s, i) =>
            s === "sep"
              ? <tr key={`sep-${i}`}><td colSpan={10} className="h-2 bg-gray-50"></td></tr>
              : <PnLRow key={s.key} row={pnl[s.key]} months={months} highlight={s.hl} />
          )}
        </tbody>
      </table>
    </div>
  );
}

function KPIBarShape(props) {
  const { x, y, width, height, payload } = props;
  return <rect x={x} y={y} width={width} height={height} fill={payload.pct >= 30 ? "#059669" : "#e11d48"} rx={4} />;
}

function KPIChart({ data }) {
  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-100 p-5 mb-6">
      <h3 className="text-lg font-bold text-gray-900 mb-4">KPI: EBITDA без аренды (% от выручки)</h3>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={data} barCategoryGap="20%">
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis dataKey="month" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} domain={[0, 50]} tickFormatter={(v) => v + "%"} />
          <Tooltip formatter={(v) => fmtPct(v)} />
          <ReferenceLine y={30} stroke="#e11d48" strokeDasharray="5 5" label={{ value: "Цель 30%", position: "right", fill: "#e11d48", fontSize: 12 }} />
          <Bar dataKey="pct" name="EBITDA без аренды %" shape={<KPIBarShape />} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function StudentsChart({ students, months }) {
  const data = months.map((m, i) => ({ month: m, plan: students.plan[i], fact: students.fact[i] }));
  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-100 p-5 mb-6">
      <h3 className="text-lg font-bold text-gray-900 mb-4">Динамика учеников</h3>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis dataKey="month" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} domain={[500, 800]} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="plan" stroke="#93c5fd" name="План" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="fact" stroke="#1e40af" name="Факт" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function RevenueChart({ pnl, months }) {
  const data = months.map((m, i) => ({
    month: m,
    plan: Math.round(pnl.revenue.plan[i] / 1000000),
    fact: Math.round(pnl.revenue.fact[i] / 1000000),
  }));
  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-100 p-5 mb-6">
      <h3 className="text-lg font-bold text-gray-900 mb-4">Выручка: План vs Факт (млн тг)</h3>
      <ResponsiveContainer width="100%" height={250}>
        <BarChart data={data} barCategoryGap="20%">
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis dataKey="month" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} />
          <Tooltip formatter={(v) => v + " млн"} />
          <Legend />
          <Bar dataKey="plan" name="План" fill="#93c5fd" radius={[4,4,0,0]} />
          <Bar dataKey="fact" name="Факт" fill="#1e40af" radius={[4,4,0,0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function PriorityBadge({ p }) {
  const cls = p === "high" || p === 1 ? "bg-rose-100 text-rose-800" : p === "medium" || p === 2 ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800";
  const label = p === "high" || p === 1 ? "Высокий" : p === "medium" || p === 2 ? "Средний" : "Низкий";
  return <span className={`inline-block px-2 py-0.5 rounded text-xs font-semibold ${cls}`}>{label}</span>;
}

function Recommendations({ items }) {
  return (
    <div className="mb-6">
      <h3 className="text-lg font-bold text-gray-900 mb-4">Рекомендации для директора</h3>
      <div className="space-y-4">
        {items.map((r, i) => (
          <div key={i} className="bg-white rounded-lg shadow-sm border-l-4 border-blue-600 p-5">
            <div className="flex items-center justify-between mb-2">
              <h4 className="font-semibold text-gray-900">{r.title}</h4>
              <PriorityBadge p={r.priority} />
            </div>
            <p className="text-sm text-gray-600 mb-2"><span className="font-medium">Проблема:</span> {r.problem}</p>
            <div className="bg-gray-50 rounded p-3 mb-2">
              {r.actions.map((a, j) => <div key={j} className="text-sm text-gray-700 py-0.5"><span className="text-blue-600 font-bold mr-1">-</span>{a}</div>)}
            </div>
            <p className="text-sm text-gray-600"><span className="font-medium">Цель:</span> {r.target}</p>
            <p className="text-sm text-emerald-600 font-semibold mt-1">Влияние: {r.impact}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function ActionPlan({ items }) {
  return (
    <div className="mb-6">
      <h3 className="text-lg font-bold text-gray-900 mb-4">Экшн-план</h3>
      <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="bg-gray-50 text-xs font-semibold text-gray-600">
              <th className="px-4 py-3 text-left">Приоритет</th>
              <th className="px-4 py-3 text-left">Действие</th>
              <th className="px-4 py-3 text-left">Срок</th>
              <th className="px-4 py-3 text-left">Ответственный</th>
              <th className="px-4 py-3 text-left">Влияние</th>
            </tr>
          </thead>
          <tbody>
            {items.map((it, i) => (
              <tr key={i} className="border-t border-gray-100 hover:bg-gray-50">
                <td className="px-4 py-3"><PriorityBadge p={it.priority} /></td>
                <td className="px-4 py-3 text-sm text-gray-800">{it.action}</td>
                <td className="px-4 py-3 text-sm text-gray-600 whitespace-nowrap">{it.deadline}</td>
                <td className="px-4 py-3 text-sm text-gray-600">{it.responsible}</td>
                <td className="px-4 py-3 text-sm text-emerald-600 font-medium">{it.impact}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ── Overview page ─────────────────────────────────────────────────────
function OwnerOverview({ onSelect }) {
  const s = REPORT.summary;
  return (
    <div>
      <h2 className="text-xl font-bold text-gray-900 mb-6">Обзор сети школ</h2>
      <div className="grid grid-cols-4 gap-4 mb-8">
        <Card title="Общая выручка (факт)" value={fmtM(s.revenue_fact)} sub={`План: ${fmtM(s.revenue_plan)}`} delta={(s.revenue_fact - s.revenue_plan) / s.revenue_plan * 100} good={false} />
        <Card title="EBITDA (факт)" value={fmtM(s.ebitda_fact)} sub={`План: ${fmtM(s.ebitda_plan)}`} delta={(s.ebitda_fact - s.ebitda_plan) / s.ebitda_plan * 100} good={false} />
        <Card title="Всего учеников" value={s.students} sub={`Отток: ${s.attrition}`} />
        <Card title="Ср. KPI (EBITDA без аренды)" value={fmtPct(s.avg_kpi)} sub="Цель: 30%" delta={s.avg_kpi - 30} good={s.avg_kpi >= 30} />
      </div>

      <div className="bg-amber-50 border-l-4 border-amber-400 rounded-lg p-5 mb-8">
        <div className="text-sm font-medium text-amber-800">Отложенное гос. финансирование (подушевое)</div>
        <div className="text-2xl font-bold text-amber-700 mt-1">{fmtM(s.pending_gov)}</div>
        <div className="text-xs text-amber-600 mt-1">Ожидается поступление в ближайшие 2-3 месяца</div>
      </div>

      <h3 className="text-lg font-bold text-gray-900 mb-4">Школы</h3>
      <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="bg-gray-50 text-xs font-semibold text-gray-600">
              <th className="px-4 py-3 text-left">Школа</th>
              <th className="px-4 py-3 text-right">Выручка (факт)</th>
              <th className="px-4 py-3 text-right">EBITDA (факт)</th>
              <th className="px-4 py-3 text-right">Ученики</th>
              <th className="px-4 py-3 text-right">KPI %</th>
              <th className="px-4 py-3 text-right">Статус</th>
            </tr>
          </thead>
          <tbody>
            {SCHOOLS.map((sch) => {
              const isAuezov = sch.id === "auezov";
              return (
                <tr key={sch.id} className="border-t border-gray-100 hover:bg-gray-50 cursor-pointer" onClick={() => onSelect(sch.id)}>
                  <td className="px-4 py-3 font-medium text-blue-700">{sch.name}</td>
                  <td className="px-4 py-3 text-right text-sm tabular-nums">{isAuezov ? fmtM(s.revenue_fact) : "—"}</td>
                  <td className="px-4 py-3 text-right text-sm tabular-nums">{isAuezov ? fmtM(s.ebitda_fact) : "—"}</td>
                  <td className="px-4 py-3 text-right text-sm">{isAuezov ? s.students : "—"}</td>
                  <td className="px-4 py-3 text-right text-sm">{isAuezov ? fmtPct(s.avg_kpi) : "—"}</td>
                  <td className="px-4 py-3 text-right">
                    {isAuezov
                      ? <span className="inline-block px-2 py-0.5 rounded text-xs font-semibold bg-emerald-100 text-emerald-800">KPI выполнен</span>
                      : <span className="inline-block px-2 py-0.5 rounded text-xs font-semibold bg-gray-100 text-gray-500">Нет данных</span>
                    }
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ── School detail page ───────────────────────────────────────────────
function SchoolDetail() {
  const r = REPORT;
  const s = r.summary;
  return (
    <div>
      <h2 className="text-xl font-bold text-gray-900 mb-1">{r.school_name}</h2>
      <p className="text-sm text-gray-500 mb-6">{r.period}</p>

      <div className="grid grid-cols-4 gap-4 mb-6">
        <Card title="Выручка" value={fmtM(s.revenue_fact)} sub={`План: ${fmtM(s.revenue_plan)}`} delta={(s.revenue_fact - s.revenue_plan) / s.revenue_plan * 100} good={false} />
        <Card title="EBITDA" value={fmtM(s.ebitda_fact)} sub={`План: ${fmtM(s.ebitda_plan)}`} delta={(s.ebitda_fact - s.ebitda_plan) / s.ebitda_plan * 100} good={false} />
        <Card title="Учеников" value={s.students} sub={`Отток: -${s.attrition} (11%)`} />
        <Card title="KPI (EBITDA без аренды)" value={fmtPct(s.avg_kpi)} sub="Цель: > 30%" delta={s.avg_kpi - 30} good={s.avg_kpi >= 30} />
      </div>

      <div className="bg-amber-50 border-l-4 border-amber-400 rounded-lg p-4 mb-6">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm font-medium text-amber-800">Ожидается гос. финансирование</div>
            <div className="text-xs text-amber-600 mt-0.5">Подушевое — задержка ~2-3 мес.</div>
          </div>
          <div className="text-xl font-bold text-amber-700">{fmtM(s.pending_gov)}</div>
        </div>
      </div>

      <RevenueChart pnl={r.pnl} months={r.months} />

      <h3 className="text-lg font-bold text-gray-900 mb-3">P&L: План vs Факт</h3>
      <PnLTable pnl={r.pnl} months={r.months} />

      <div className="grid grid-cols-2 gap-6">
        <KPIChart data={r.kpi} />
        <StudentsChart students={r.students} months={r.months} />
      </div>

      <Recommendations items={r.recommendations} />
      <ActionPlan items={r.action_plan} />
    </div>
  );
}

// ── Main App ──────────────────────────────────────────────────────────
export default function App() {
  const [page, setPage] = useState("overview");

  return (
    <div className="flex min-h-screen bg-gray-50">
      {/* Sidebar */}
      <div className="w-64 bg-gray-800 text-white flex-shrink-0">
        <div className="p-5 border-b border-gray-700">
          <div className="text-lg font-bold text-blue-400">Finance Dashboard</div>
          <div className="text-xs text-gray-400 mt-1">Школы Казахстана</div>
        </div>
        <div className="p-4">
          <div
            className={`px-4 py-3 rounded-lg cursor-pointer text-sm mb-1 transition-colors ${page === "overview" ? "bg-blue-700 text-white" : "text-gray-300 hover:bg-gray-700"}`}
            onClick={() => setPage("overview")}
          >
            Обзор сети
          </div>
          <div className="text-xs text-gray-500 font-semibold uppercase tracking-wider px-4 mt-4 mb-2">Школы</div>
          {SCHOOLS.map((s) => (
            <div
              key={s.id}
              className={`px-4 py-2.5 rounded-lg cursor-pointer text-sm mb-0.5 transition-colors ${page === s.id ? "bg-blue-700 text-white" : "text-gray-300 hover:bg-gray-700"}`}
              onClick={() => setPage(s.id)}
            >
              {s.name}
            </div>
          ))}
        </div>
        <div className="p-4 mt-auto">
          <button className="w-full py-2.5 bg-blue-600 hover:bg-blue-700 rounded-lg text-sm font-medium transition-colors">
            + Добавить школу
          </button>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 p-8 overflow-auto">
        {page === "overview" ? (
          <OwnerOverview onSelect={setPage} />
        ) : page === "auezov" ? (
          <SchoolDetail />
        ) : (
          <div className="flex flex-col items-center justify-center h-64 text-gray-400">
            <div className="text-4xl mb-3">📊</div>
            <div className="text-lg font-medium">Данные для школы "{SCHOOLS.find(s => s.id === page)?.name}" пока не подключены</div>
            <div className="text-sm mt-1">Добавьте ссылку на Google Sheet в настройках</div>
          </div>
        )}
      </div>
    </div>
  );
}
