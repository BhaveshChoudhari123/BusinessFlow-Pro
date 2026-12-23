import React, { useState } from "react";
import {
  AreaChart,
  Area,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";
import {
  ArrowUpRight,
  ArrowDownRight,
  TrendingUp,
  Wallet,
  Receipt,
  ShoppingBag,
  Users,
  Boxes,
  Banknote,
  TriangleAlert,
  ChartNoAxesCombined,
  ArrowRight,
  CircleAlert,
  PackageOpen,
  CalendarDays,
  Sparkles,
  ShieldAlert,
  ChevronRight,
} from "lucide-react";
import {
  cash,
  number,
  label,
  Load,
  useApp,
  useData,
  Button,
  Grid,
  Empty,
  Row,
} from "./components/ui";
import { can } from "./config";
const palette = [
  "#635bff",
  "#14b89d",
  "#f6ac43",
  "#5799ff",
  "#df78bd",
  "#79869f",
];
const metrics: any = {
  revenue: ["Total revenue", Banknote, "finance", "revenue"],
  profit: ["Net profit", TrendingUp, "finance", "profit"],
  expenses: ["Total expenses", Wallet, "expenses", "expenses"],
  orders: ["Total orders", ShoppingBag, "orders", "orders"],
  pending: ["Pending payments", Receipt, "invoices", "payments"],
  at_risk: ["Revenue at risk", ShieldAlert, "leakage", "risk"],
  customers: ["Active customers", Users, "customers", "customers"],
  inventory_value: ["Inventory value", Boxes, "products", "movement"],
  low_stock: ["Low stock", TriangleAlert, "products", "movement"],
  growth: ["Revenue growth", ChartNoAxesCombined, "analytics", "revenue"],
  gross_profit: ["Gross profit", Banknote, "ledger", "profit"],
  cash_flow: ["Cash flow", Wallet, "ledger", "payments"],
  payable: ["Accounts payable", Receipt, "purchases", "expenses"],
};
const fmt = (v: number) =>
  Math.abs(v) >= 1e6
    ? number(v / 1e6) + "m"
    : Math.abs(v) >= 1000
      ? number(v / 1000) + "k"
      : number(v);
function Card({ k, data, index, small = false }: any) {
  const { me, go } = useApp();
  const [name, Icon, to, line] = metrics[k],
    v = data.current[k],
    prev = data.previous[k];
  const change = prev ? (100 * (Number(v) - prev)) / Math.abs(prev) : null;
  const colorful = palette[index % palette.length];
  const value = ["orders", "customers", "low_stock"].includes(k)
    ? number(v)
    : k === "growth"
      ? v == null
        ? "—"
        : number(v) + "%"
      : cash(v, me.company.settings.currency, true);
  return (
    <button
      className={"panel stat " + (small ? "mini" : "")}
      onClick={() => go(to)}
      title={"Open " + name + " · " + value}
    >
      <div className="statHead">
        <span style={{ background: colorful + "17", color: colorful }}>
          <Icon size={18} />
        </span>
        {name}
      </div>
      <strong>{value}</strong>
      {!small && (
        <div className="between">
          <div className="change">
            {change != null ? (
              <>
                <span
                  className={change >= 0 !== (k === "expenses") ? "up" : "down"}
                >
                  {change >= 0 ? <ArrowUpRight /> : <ArrowDownRight />}
                  {Math.abs(change).toFixed(1)}%
                </span>
                <small>vs prior</small>
              </>
            ) : (
              <small>
                {prev === undefined ? "Current snapshot" : "No prior activity"}
              </small>
            )}
          </div>
          <div className="spark">
            <ResponsiveContainer
              initialDimension={{ width: 280, height: 150 }}
              width="100%"
              height={34}
            >
              <LineChart data={data.series}>
                <Line
                  type="monotone"
                  dataKey={line}
                  stroke={colorful}
                  strokeWidth={2}
                  dot={false}
                  isAnimationActive={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </button>
  );
}
export function Trend({ data, keys, height = 250, onSelect }: any) {
  const [hide, t] = useState<string[]>([]);
  return (
    <>
      <div className="legend">
        {keys.map((key, i) => (
          <button
            key={key}
            style={{ opacity: hide.includes(key) ? 0.4 : 1 }}
            onClick={() =>
              t(
                hide.includes(key)
                  ? hide.filter((x) => x !== key)
                  : [...hide, key],
              )
            }
          >
            <i style={{ background: palette[i] }} />
            {label(key)}
          </button>
        ))}
      </div>
      <div style={{ height, width: "100%" }}>
        <ResponsiveContainer
          initialDimension={{ width: 280, height: 150 }}
          width="100%"
          height="100%"
        >
          <AreaChart
            data={data.map((x) => ({
              ...x,
              ...Object.fromEntries(
                keys.filter((k) => x[k] != null).map((k) => [k, Number(x[k])]),
              ),
            }))}
            margin={{ top: 10, right: 12, left: -8, bottom: 2 }}
            onClick={(e) => {
              if (onSelect && e?.activeLabel) onSelect(e.activeLabel);
            }}
          >
            <defs>
              {keys.map((k, i) => (
                <linearGradient
                  key={k}
                  id={"shade" + k}
                  x1="0"
                  y1="0"
                  x2="0"
                  y2="1"
                >
                  <stop offset="0%" stopColor={palette[i]} stopOpacity={0.22} />
                  <stop
                    offset="100%"
                    stopColor={palette[i]}
                    stopOpacity={0.01}
                  />
                </linearGradient>
              ))}
            </defs>
            <CartesianGrid
              stroke="var(--border)"
              strokeDasharray="3 4"
              vertical={false}
            />
            <XAxis
              dataKey="date"
              tickLine={false}
              axisLine={false}
              tickFormatter={(v) =>
                String(v).length === 10
                  ? new Date(v + "T12:00").toLocaleDateString("en-GB", {
                      day: "numeric",
                      month: "short",
                    })
                  : v
              }
              minTickGap={23}
              dy={9}
              fontSize={11}
            />
            <YAxis
              tickFormatter={fmt}
              tickLine={false}
              axisLine={false}
              fontSize={11}
              width={60}
            />
            <Tooltip
              contentStyle={{
                background: "var(--card)",
                borderColor: "var(--border)",
                borderRadius: 10,
                fontSize: 12,
              }}
              formatter={(v: any, k) => [number(v), label(String(k))]}
            />
            {keys.map((k, i) => (
              <Area
                key={k}
                type="monotone"
                dataKey={k}
                hide={hide.includes(k)}
                stroke={palette[i]}
                strokeWidth={2.5}
                fill={"url(#shade" + k + ")"}
                isAnimationActive={false}
              />
            ))}
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </>
  );
}
function Ring({ data, name, to }: any) {
  const { go } = useApp();
  const total = data.reduce((n, x) => n + Number(x.value), 0);
  return (
    <div className="panel pad">
      <div className="between">
        <h3>{name}</h3>
        <button
          aria-label={"Open " + name}
          className="icon"
          onClick={() => go(to)}
        >
          <ArrowUpRight />
        </button>
      </div>
      {!total ? (
        <Empty text="No activity in this period" />
      ) : (
        <>
          <div className="donut">
            <ResponsiveContainer
              initialDimension={{ width: 280, height: 150 }}
              width="100%"
              height={175}
            >
              <PieChart>
                <Pie
                  data={data.map((x) => ({ ...x, value: Number(x.value) }))}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={59}
                  outerRadius={78}
                  paddingAngle={3}
                  cornerRadius={4}
                  stroke="none"
                  onClick={() => go(to)}
                  isAnimationActive={false}
                >
                  {data.map((x, i) => (
                    <Cell key={i} fill={palette[i % 6]} />
                  ))}
                </Pie>
                <Tooltip formatter={(v: any) => number(v)} />
              </PieChart>
            </ResponsiveContainer>
            <div>
              <b>{fmt(total)}</b>
              <small>Total</small>
            </div>
          </div>
          <div className="ringlist">
            {data.map((x, i) => (
              <button key={x.name} onClick={() => go(to)}>
                <i style={{ background: palette[i % 6] }} />
                {x.name}
                <b>{Math.round((100 * x.value) / total)}%</b>
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
function Rank({ name, data, to }: any) {
  const { go } = useApp();
  const max = Math.max(...data.map((x) => Math.abs(x.value)), 1);
  return (
    <div className="panel pad">
      <h3>{name}</h3>
      {!data.length ? (
        <Empty />
      ) : (
        data.slice(0, 6).map((x) => (
          <button className="rank" key={x.name} onClick={() => go(to)}>
            <span className="between">
              {x.name}
              <b>{number(x.value)}</b>
            </span>
            <span className="bar">
              <i style={{ width: (Math.abs(x.value) * 100) / max + "%" }} />
            </span>
          </button>
        ))
      )}
    </div>
  );
}
export default function Dashboard({ kind: k }: any) {
  const { me, range, go, open, dates } = useApp();
  const [interval, choose] = useState("auto");
  const state = useData("dashboard?" + range + "&interval=" + interval);
  const access = me.role !== "Employee";
  const analytics = k === "analytics",
    finance = k === "finance";
  const follow = useData(
    "leads?limit=5&sort=due&desc=false",
    can(me.role, "leads"),
  );
  const work = useData(
    "tasks?limit=5&sort=due&desc=false",
    can(me.role, "tasks"),
  );
  const tx = useData("payments?limit=5", can(me.role, "payments"));
  return (
    <Load state={state}>
      {(data) => {
        const c = data.current;
        const keys = Object.keys(metrics).filter((key) => key in c);
        const primary = finance
          ? ["revenue", "gross_profit", "profit", "cash_flow"]
          : keys.slice(0, 4);
        const reveal = (x: any) => {
          if (String(x).length === 10) dates(x, x);
        };
        return (
          <div className="stack">
            <div className="cards">
              {primary.map((key, i) => (
                <Card k={key} data={data} key={key} index={i} />
              ))}
            </div>
            <div className="split">
              <div className="panel pad chart">
                <div className="between">
                  <h3>
                    {access
                      ? analytics
                        ? "Profit trend"
                        : "Revenue vs expenses"
                      : "Order activity"}
                  </h3>
                  <select
                    aria-label="Group by"
                    value={interval}
                    onChange={(e) => choose(e.target.value)}
                  >
                    {["auto", "day", "week", "month", "year"].map((x) => (
                      <option key={x} value={x}>
                        {label(x)}
                      </option>
                    ))}
                  </select>
                </div>
                <Trend
                  data={data.series}
                  keys={
                    access
                      ? analytics
                        ? ["profit", "revenue"]
                        : ["revenue", "expenses"]
                      : ["orders", "customers"]
                  }
                  onSelect={reveal}
                  height={238}
                />
              </div>
              <Ring
                data={access && !analytics ? data.categories : data.status}
                name={
                  access && !analytics ? "Sales by category" : "Order status"
                }
                to="orders"
              />
            </div>
            {!analytics && !finance && (
              <div className="split">
                <div className="panel">
                  <div className="between sectionHead">
                    <h3>Recent orders</h3>
                    <button className="link" onClick={() => go("orders")}>
                      View all <ArrowRight size={14} />
                    </button>
                  </div>
                  <Grid
                    rows={data.recent}
                    cols={["name", "customer", "amount", "status"]}
                    open={(x) => open("orders", x)}
                  />
                </div>
                <div className="panel pad">
                  <h3>Needs attention</h3>
                  {c.at_risk != null && (
                    <button className="attention" onClick={() => go("leakage")}>
                      <span className="alertIcon">
                        <ShieldAlert />
                      </span>
                      <div>
                        <b>Settlement review</b>
                        <small>
                          {cash(c.at_risk, me.company.settings.currency)} under
                          review
                        </small>
                      </div>
                      <ChevronRight />
                    </button>
                  )}
                  <button className="attention" onClick={() => go("products")}>
                    <span className="alertIcon amber">
                      <PackageOpen />
                    </span>
                    <div>
                      <b>Low stock</b>
                      <small>{c.low_stock} products at reorder level</small>
                    </div>
                    <ChevronRight />
                  </button>
                  {work.data && (
                    <button className="attention" onClick={() => go("tasks")}>
                      <span className="alertIcon violet">
                        <CalendarDays />
                      </span>
                      <div>
                        <b>Upcoming tasks</b>
                        <small>
                          {work.data.rows.find((x) => x.status !== "Completed")
                            ?.name || "No pending tasks on this page"}
                        </small>
                      </div>
                      <ChevronRight />
                    </button>
                  )}
                  <button className="ask" onClick={() => go("assistant")}>
                    <Sparkles size={15} /> Ask Flow AI <ArrowRight size={15} />
                  </button>
                </div>
              </div>
            )}
            <div className="cards secondary">
              {keys
                .filter((x) => !primary.includes(x))
                .map((key, i) => (
                  <Card k={key} data={data} key={key} index={i} small />
                ))}
            </div>
            {finance && (
              <div className="panel pad">
                <h3>Period breakdown</h3>
                <div className="details">
                  {Object.keys(c).map((f) => (
                    <div key={f}>
                      <small>{label(f)}</small>
                      <strong>
                        <ValLocal k={f} v={c[f]} />
                      </strong>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {analytics && (
              <>
                <div className="panel pad">
                  <h3>Stock movement by product</h3>
                  <p className="sub">
                    {data.inventory.fast} with 10+ units sold ·{" "}
                    {data.inventory.slow} with 1–2 units · {data.inventory.dead}{" "}
                    without sales in this period
                  </p>
                </div>
                <div className="two">
                  <Rank
                    name="Top products · units"
                    data={data.top}
                    to="products"
                  />
                  <Rank
                    name="Customer spend"
                    data={data.buyers}
                    to="customers"
                  />
                  <div className="panel pad">
                    <h3>
                      Customer acquisition · {data.repeat_rate}% repeat buyers
                    </h3>
                    <Trend keys={["customers"]} data={data.series} />
                  </div>
                  <div className="panel pad">
                    <h3>Collections and activity</h3>
                    <Trend
                      keys={
                        me.role === "Manager"
                          ? ["payments", "movement"]
                          : ["payments", "settled", "risk"]
                      }
                      data={data.series}
                    />
                  </div>
                </div>
                <Button onClick={() => go("reports")}>
                  Export source reports
                </Button>
              </>
            )}
            {!analytics && (
              <div className="two">
                {[
                  [tx, "payments", ["name", "amount", "status"]],
                  [follow, "leads", ["name", "due", "status"]],
                  [work, "tasks", ["name", "due", "status"]],
                ].map(
                  ([res, kind, cols]: any) =>
                    res.data && (
                      <div key={kind} className="panel">
                        <h3 className="sectionHead">
                          {kind === "leads"
                            ? "Customer follow-ups"
                            : kind === "tasks"
                              ? "Tasks"
                              : "Recent transactions"}
                        </h3>
                        <Grid
                          rows={res.data.rows}
                          cols={cols}
                          open={(x) => open(kind, x)}
                        />
                      </div>
                    ),
                )}
                <div className="panel">
                  <h3 className="sectionHead">Low-stock products</h3>
                  <Grid
                    rows={data.low}
                    cols={["name", "stock", "reserved", "reorder"]}
                    open={(x) => open("products", x)}
                  />
                </div>
              </div>
            )}
          </div>
        );
      }}
    </Load>
  );
}
function ValLocal({ k, v }: any) {
  const { me } = useApp();
  return (
    <>
      {["growth", "margin"].includes(k)
        ? v == null
          ? "—"
          : number(v) + "%"
        : ["orders", "customers", "new_customers", "low_stock"].includes(k)
          ? v
          : cash(v, me.company.settings.currency)}
    </>
  );
}
