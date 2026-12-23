import React, { useState } from "react";
import {
  Plus,
  Send,
  Copy,
  Download,
  Trash2,
  Sparkles,
  FileUp,
} from "lucide-react";
import {
  cash,
  label,
  Load,
  useApp,
  useData,
  Button,
  Grid,
  Empty,
  Row,
  api,
  client,
  downloadText,
  Busy,
  base,
} from "./components/ui";
import { Trend } from "./Dashboard";
export function Reconciliation({ kind }: any) {
  const { me, range, go, form, open } = useApp();
  const [period, filter] = useState(false),
    [q, set] = useState(""),
    [s, status] = useState(kind === "leakage" ? "Open" : "All"),
    [page, p] = useState(0);
  const result = useData("reconciliation" + (period ? "?" + range : ""));
  return (
    <Load state={result}>
      {({ totals: t, rows }) => {
        const subset = rows.filter(
          (x) =>
            (s === "All" ||
              (s === "Open" && !["Matched", "Resolved"].includes(x.status)) ||
              s === x.status) &&
            JSON.stringify(x).toLowerCase().includes(q.toLowerCase()),
        );
        const buckets = [0, 8, 16, 31].map((age, i) => ({
          date: ["0–7 days", "8–15 days", "16–30 days", "31+ days"][i],
          risk: rows
            .filter((x) => x.age >= age && x.age < [8, 16, 31, Infinity][i])
            .reduce((a, x) => a + Number(x.risk), 0),
        }));
        const investigate = (x: Row) =>
          form("investigate", "Review " + x.name, {
            initial: { ...x.case, key: x.key },
            path: "discrepancies",
            hint:
              x.reason +
              " · Difference " +
              cash(x.difference, me.company.settings.currency) +
              " · " +
              (x.references?.join(", ") || "No linked payout") +
              (x.suggested?.length
                ? " · Possible matches " + x.suggested.join(", ")
                : ""),
          });
        return (
          <div className="stack">
            <div className="cards">
              {["expected", "actual", "difference", "risk"].map((k, i) => (
                <div className="panel pad" key={k}>
                  <small>
                    {
                      [
                        "Expected net",
                        "Actual net",
                        "Net difference",
                        "At risk · under review",
                      ][i]
                    }
                  </small>
                  <h2 className="mt-2">
                    {cash(t[k], me.company.settings.currency)}
                  </h2>
                </div>
              ))}
            </div>
            <div className="split">
              <div className="panel pad">
                <h3>Settlement aging</h3>
                <Trend data={buckets} keys={["risk"]} height={165} />
              </div>
              <div className="panel pad">
                <h3>Investigation outcomes</h3>
                <div className="details">
                  {[
                    "open",
                    "loss",
                    "recovered",
                    "resolved",
                    "accuracy",
                    "recovery_rate",
                  ].map((k) => (
                    <div key={k}>
                      <small>
                        {k === "loss"
                          ? "Confirmed loss"
                          : k === "accuracy"
                            ? "Match rate"
                            : label(k)}
                      </small>
                      <strong>
                        {["loss", "recovered"].includes(k)
                          ? cash(t[k], me.company.settings.currency)
                          : ["accuracy", "recovery_rate"].includes(k)
                            ? t[k] === null
                              ? "—"
                              : t[k] + "%"
                            : t[k]}
                      </strong>
                    </div>
                  ))}
                </div>
              </div>
            </div>
            <div className="panel">
              <div className="tools">
                <input
                  className="smallinput"
                  placeholder="Find reference"
                  value={q}
                  onChange={(e) => {
                    set(e.target.value);
                    p(0);
                  }}
                />
                <select
                  aria-label="Match status"
                  value={s}
                  onChange={(e) => {
                    status(e.target.value);
                    p(0);
                  }}
                >
                  {[
                    "All",
                    "Open",
                    ...new Set<string>(rows.map((x) => x.status)),
                  ].map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
                <label className="tick">
                  <input
                    type="checkbox"
                    checked={period}
                    onChange={(e) => filter(e.target.checked)}
                  />
                  Use date range
                </label>
                <Button variant="outline" onClick={() => go("imports")}>
                  <FileUp />
                  Import
                </Button>
                <Button
                  onClick={() =>
                    form("allocate", "Manual allocation", {
                      path: "reconciliation/allocate",
                      hint: "Allocate the full payout. Saving replaces its previous splits.",
                    })
                  }
                >
                  Match manually
                </Button>
              </div>
              <Grid
                rows={subset.slice(page * 20, page * 20 + 20)}
                cols={[
                  "name",
                  "expected",
                  "actual",
                  "difference",
                  "status",
                  "age",
                ]}
                open={investigate}
                action={(x) =>
                  x.case.id ? (
                    <button
                      className="link"
                      onClick={() => open("cases", x.case)}
                    >
                      Case notes
                    </button>
                  ) : (
                    <button className="link" onClick={() => investigate(x)}>
                      Review
                    </button>
                  )
                }
              />
              <div className="tools">
                <small>
                  {subset.length} references · Select a row to investigate
                </small>
                <Button
                  variant="outline"
                  disabled={!page}
                  onClick={() => p(page - 1)}
                >
                  Previous
                </Button>
                <Button
                  variant="outline"
                  disabled={(page + 1) * 20 >= subset.length}
                  onClick={() => p(page + 1)}
                >
                  Next
                </Button>
              </div>
            </div>
          </div>
        );
      }}
    </Load>
  );
}
export function Forecast() {
  const [days, set] = useState(30),
    [id, select] = useState(0);
  const list = useData("forecasting?days=" + days);
  const pid = id || list.data?.[0]?.id;
  const detail = useData(
    "forecasting?days=" + days + "&product_id=" + pid,
    !!pid,
  );
  return (
    <div className="stack">
      <div className="panel pad">
        <div className="between">
          <h3>Unit demand · select a product below</h3>
          <select value={days} onChange={(e) => set(+e.target.value)}>
            {[7, 30, 90].map((n) => (
              <option value={n} key={n}>
                {n} days
              </option>
            ))}
          </select>
        </div>
        {detail.data?.map((x) => (
          <React.Fragment key={x.id}>
            <p className="sub">
              {x.name} · {x.model} · {x.confidence}
            </p>
            <Trend
              data={[
                ...x.history.map((y, i) => ({
                  date: "D" + (i - x.history.length + 1),
                  units: y,
                })),
                ...x.prediction.map((y, i) => ({
                  date: "D+" + (i + 1),
                  forecast: y,
                })),
              ]}
              keys={["units", "forecast"]}
              height={205}
            />
            {Object.keys(x.scores).length > 0 && (
              <Grid
                rows={Object.entries(x.scores).map(([model, v]: any) => ({
                  model,
                  ...v,
                }))}
              />
            )}
          </React.Fragment>
        ))}
      </div>
      <div className="panel">
        <Load state={list}>
          {(rows) => (
            <Grid
              rows={rows}
              cols={[
                "name",
                "available",
                "demand",
                "shortage",
                "buy",
                "reorder_date",
                "confidence",
              ]}
              open={(x) => select(x.id)}
            />
          )}
        </Load>
      </div>
    </div>
  );
}
export function Anomalies() {
  const state = useData("anomalies"),
    { form } = useApp();
  return (
    <div className="panel">
      <p className="sectionHead sub">
        Select an alert to investigate. Scores prioritize review and do not
        establish fraud.
      </p>
      <Load state={state}>
        {(rows) => (
          <Grid
            rows={rows}
            cols={["name", "score", "risk", "reason", "comparison", "status"]}
            open={(x) =>
              form("review", "Review " + x.name, {
                path: "anomalies",
                initial: { key: x.key },
                hint: x.reason + " · " + x.model + " · " + x.action,
              })
            }
          />
        )}
      </Load>
    </div>
  );
}
export function Assistant() {
  const { me, submit, busy } = useApp();
  const list = useData("assistant");
  const [thread, set] = useState(() => crypto.randomUUID()),
    [q, input] = useState("");
  const all: Row[] = list.data || [],
    messages = all.filter((x) => x.thread === thread);
  const prompts =
    me.role === "Employee"
      ? ["Which products have low stock?"]
      : [
          "Compare this month with last month",
          "Show overdue invoices",
          "Which products are selling the most?",
          "What are my top five expenses?",
          "Which products have low stock?",
          ...(me.role === "Manager"
            ? []
            : ["How much is under investigation?"]),
        ];
  const send = (question: string) => {
    if (question.trim()) {
      submit("assistant", { thread, question }, undefined, undefined, "chat");
      input("");
    }
  };
  const text = (m: Row) =>
    [
      m.question,
      m.answer,
      ...m.details.rows.map((x) =>
        Object.entries(x)
          .map(([k, v]) => label(k) + " " + v)
          .join(" · "),
      ),
      m.details.note,
    ].join("\n");
  return (
    <div className="chat">
      <aside className="panel pad">
        <Button onClick={() => set(crypto.randomUUID())}>
          <Plus />
          New conversation
        </Button>
        {[...new Set(all.map((x) => x.thread))].reverse().map((t) => (
          <button
            className={"thread " + (thread === t ? "selected" : "")}
            key={t}
            onClick={() => set(t)}
          >
            {all.find((x) => x.thread === t)?.name}
          </button>
        ))}
      </aside>
      <div className="panel pad">
        <div className="between">
          <h3>Flow AI</h3>
          {!!messages.length && (
            <div className="actions">
              <button
                title="Export conversation"
                className="icon"
                onClick={() =>
                  downloadText("flow.txt", messages.map(text).join("\n\n"))
                }
              >
                <Download />
              </button>
              <button
                title="Clear conversation"
                className="icon"
                onClick={() => {
                  if (window.confirm("Clear this conversation?"))
                    submit("assistant", { thread, clear: true });
                }}
              >
                <Trash2 />
              </button>
            </div>
          )}
        </div>
        {!messages.length && (
          <div className="welcome">
            <Sparkles />
            <h2>What would you like to check?</h2>
            <p>Read-only answers from {me.company.name}</p>
            {prompts.map((q) => (
              <Button key={q} variant="outline" onClick={() => send(q)}>
                {q}
              </Button>
            ))}
          </div>
        )}
        {messages.map((m) => (
          <div key={m.id} className="message">
            <b>{m.question}</b>
            <div className="between">
              <p>{m.answer}</p>
              <button
                className="icon"
                title="Copy answer"
                onClick={() => navigator.clipboard.writeText(text(m))}
              >
                <Copy />
              </button>
            </div>
            <Grid
              rows={m.details.rows}
              cols={[
                ...new Set<string>(
                  m.details.rows.flatMap((x) => Object.keys(x)),
                ),
              ]}
            />
            {m.details.rows[0]?.metric && (
              <Trend
                data={m.details.rows.map((x) => ({ ...x, date: x.metric }))}
                keys={["current", "prior_month"]}
                height={175}
              />
            )}
            <small>{m.details.note}</small>
          </div>
        ))}
        {busy && <p>Checking records…</p>}
        <form
          className="tools"
          onSubmit={(e) => {
            e.preventDefault();
            send(q);
          }}
        >
          <input
            className="flex-1"
            value={q}
            placeholder="Ask about your business…"
            onChange={(e) => input(e.target.value)}
          />
          <Button disabled={busy} aria-label="Send">
            <Send />
          </Button>
        </form>
      </div>
    </div>
  );
}
