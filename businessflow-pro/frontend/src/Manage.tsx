import React, { useState } from "react";
import {
  FileDown,
  Plus,
  UploadCloud,
  FileSpreadsheet,
  Mail,
  Paperclip,
  CheckCheck,
} from "lucide-react";
import {
  useApp,
  api,
  base,
  Grid,
  label,
  useData,
  Load,
  Button,
  client,
  downloadText,
  Row,
  Busy,
} from "./components/ui";
import { Editor, Records, Upload } from "./Records";
export function Imports() {
  const { me, notify } = useApp();
  const kinds = [
    ...(me.role !== "Accountant"
      ? ["customers", "products", "suppliers", "movements", "orders"]
      : []),
    ...(me.role !== "Manager"
      ? [
          "bank",
          "gateway",
          "courier",
          "marketplace",
          "payments",
          "expenses",
          "expected",
          "refunds",
          "commissions",
        ]
      : []),
  ];
  const [k, kind] = useState(kinds[0]),
    [file, pick] = useState<File>(),
    [data, set] = useState<any>(),
    [map, mapping] = useState<Row>({}),
    [pending, b] = useState(false),
    [changed, c] = useState(false);
  const change = (f?: File) => {
    pick(f);
    set(undefined);
    mapping({});
    c(false);
  };
  async function preview(confirm = false) {
    if (!file) return;
    b(true);
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("mapping", JSON.stringify(map));
      form.append("confirm", String(confirm));
      const result = await api("import/" + k, form);
      set(result);
      c(false);
      if (confirm) {
        client.invalidateQueries();
        notify("Imported " + result.success + " records");
      }
    } catch (e: any) {
      notify(e.message, true);
    } finally {
      b(false);
    }
  }
  return (
    <div className="stack">
      <div className="panel pad">
        <div className="tools">
          <select
            aria-label="File type"
            value={k}
            onChange={(e) => {
              kind(e.target.value);
              change(file);
            }}
          >
            {kinds.map((x) => (
              <option key={x} value={x}>
                {x === "expected" ? "Expected order report" : label(x)}
              </option>
            ))}
          </select>
          {["csv", "xlsx"].map((f) => (
            <a
              key={f}
              className="link"
              href={base + "templates/" + k + "." + f}
            >
              <FileDown size={15} />
              {f.toUpperCase()} template
            </a>
          ))}
        </div>
        <label
          className="drop"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault();
            change(e.dataTransfer.files[0]);
          }}
        >
          <UploadCloud />
          {file?.name || "Drop a file here or browse"}
          <small>CSV or XLSX · 5 MB · up to 5,000 rows</small>
          <input
            type="file"
            hidden
            accept=".xlsx,.csv"
            onChange={(e) => change(e.target.files?.[0])}
          />
        </label>
        {data && (
          <>
            <div className="formgrid my-4">
              {data.fields.map((f) => (
                <label key={f}>
                  {label(f)}
                  <select
                    value={map[f] ?? (data.columns.includes(f) ? f : "")}
                    onChange={(e) => {
                      mapping({ ...map, [f]: e.target.value });
                      c(true);
                    }}
                  >
                    <option value="">Skip</option>
                    {data.columns.map((v) => (
                      <option key={v}>{v}</option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
            <Grid
              rows={data.preview.map((row) =>
                Object.fromEntries(data.columns.map((k, i) => [k, row[i]])),
              )}
            />
            <p className="notice my-4">
              {data.duplicate ? "Already imported · " : ""}
              {data.success} {data.confirmed ? "imported" : "valid"} ·{" "}
              {data.failed} failed{" "}
              {changed ? " · Preview again to validate mapping" : ""}
            </p>
            {data.failed > 0 && (
              <>
                <Grid rows={data.errors.slice(0, 10)} cols={["row", "error"]} />
                <button
                  className="link"
                  onClick={() =>
                    downloadText(
                      "import-errors.json",
                      JSON.stringify(data.errors, null, 2),
                    )
                  }
                >
                  Download errors
                </button>
              </>
            )}
          </>
        )}
        <div className="tools">
          <Button disabled={!file || pending} onClick={() => preview()}>
            {pending ? <Busy /> : "Preview and validate"}
          </Button>
          {data && (
            <Button
              disabled={
                changed ||
                pending ||
                data.duplicate ||
                data.confirmed ||
                !data.success
              }
              onClick={() => preview(true)}
            >
              Import valid rows
            </Button>
          )}
        </div>
      </div>
      <h3>Import history</h3>
      <Records kind="imports" />
    </div>
  );
}
export function Reports() {
  const { range, submit } = useApp();
  const list = useData("reports"),
    jobs = useData("reports/queue");
  const [kind, set] = useState("sales"),
    [fmt, format] = useState("xlsx");
  return (
    <Load state={list}>
      {(rows) => (
        <div className="stack">
          <div className="panel">
            <div className="tools">
              <b>Background export</b>
              <select
                value={kind}
                aria-label="Report"
                onChange={(e) => set(e.target.value)}
              >
                {rows.map((x) => (
                  <option key={x} value={x}>
                    {label(x)}
                  </option>
                ))}
              </select>
              <select
                value={fmt}
                aria-label="Format"
                onChange={(e) => format(e.target.value)}
              >
                {["xlsx", "pdf", "csv"].map((x) => (
                  <option key={x}>{x}</option>
                ))}
              </select>
              <Button
                onClick={() =>
                  submit("reports/queue", {
                    kind,
                    fmt,
                    ...Object.fromEntries(new URLSearchParams(range)),
                  })
                }
              >
                Queue report
              </Button>
              <Button variant="outline" onClick={() => jobs.refetch()}>
                Refresh queue
              </Button>
            </div>
            {!!jobs.data?.length && (
              <Grid
                rows={jobs.data}
                cols={["name", "fmt", "start", "end", "status"]}
                action={(x) =>
                  x.status === "Ready" ? (
                    <a
                      className="link"
                      href={base + "reports/download/" + x.id}
                    >
                      Download
                    </a>
                  ) : null
                }
              />
            )}
          </div>
          <div className="reports">
            {rows.map((k) => (
              <div className="panel pad" key={k}>
                <FileSpreadsheet size={20} />
                <h3>{label(k)}</h3>
                <small>
                  {[
                    "inventory",
                    "forecast",
                    "payables",
                    "outstanding",
                  ].includes(k)
                    ? "Current snapshot"
                    : "Selected period"}
                </small>
                <div className="actions mt-4">
                  {["csv", "xlsx", "pdf"].map((fmt) => (
                    <a
                      className="btn outlineBtn"
                      key={fmt}
                      href={base + "reports/" + k + "." + fmt + "?" + range}
                    >
                      {fmt.toUpperCase()}
                    </a>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </Load>
  );
}
export function Management({ kind: k }: any) {
  const { me, form, submit, confirm, go, alerts } = useApp();
  const state = useData(k, ["team", "integrations"].includes(k));
  const co = me.company,
    u = me.user;
  if (k === "team")
    return (
      <div className="panel">
        <div className="tools">
          <Button
            onClick={() =>
              form("invite", "Invite member", { path: "account/invite" })
            }
          >
            <Mail />
            Invite member
          </Button>
        </div>
        <Load state={state}>
          {(rows) => (
            <Grid
              rows={rows}
              cols={["name", "email", "role"]}
              action={(x) =>
                x.id !== me.mid && (
                  <button
                    className="link"
                    onClick={() =>
                      form("role", "Change role · " + x.name, {
                        initial: x,
                        path: "account/role",
                      })
                    }
                  >
                    Change role
                  </button>
                )
              }
            />
          )}
        </Load>
      </div>
    );
  if (k === "settings")
    return (
      <div className="panel pad">
        <div className="tools">
          <Upload kind="company" id={co.id} />
          <small>Company logo for invoices</small>
        </div>
        <Editor
          spec={{
            kind: "settings",
            initial: { ...co.settings, name: co.name },
            path: "settings",
            submit: "Save company",
          }}
        />
      </div>
    );
  if (k === "profile")
    return (
      <div className="stack">
        <div className="panel pad">
          <h3>{u.name}</h3>
          <p className="sub">
            {u.email} · {me.role} · {u.verified ? "Verified" : "Unverified"}
          </p>
          <div className="actions">
            <Upload kind="profile" id={u.id} />
            {!u.verified && (
              <Button onClick={() => submit("account/verify", {})}>
                Resend verification
              </Button>
            )}
            <Button
              variant="outline"
              onClick={() =>
                form("profile", "Edit profile", {
                  path: "account/profile",
                  initial: { name: u.name, ...u.preferences },
                })
              }
            >
              Edit profile and alerts
            </Button>
          </div>
        </div>
        <div className="panel pad">
          <h3 className="mb-4">Account security</h3>
          <div className="actions">
            {[
              ["password", "Change password"],
              [
                me.otp ? "disable-otp" : "setup",
                me.otp ? "Disable authenticator" : "Set up authenticator",
              ],
              ["deactivate", "Deactivate account"],
            ].map(([id, name]) => (
              <Button
                variant={id === "deactivate" ? "destructive" : "outline"}
                key={id}
                onClick={() =>
                  form(id, name, { path: "account/" + id, submit: name })
                }
              >
                {name}
              </Button>
            ))}
          </div>
        </div>
        <div className="panel pad">
          <h3>Companies</h3>
          <Grid
            rows={me.companies}
            cols={["name", "role"]}
            action={(x) =>
              x.id === co.id ? (
                "Current"
              ) : (
                <button
                  className="link"
                  onClick={() => submit("account/switch", { id: x.id })}
                >
                  Switch
                </button>
              )
            }
          />
          <Button
            className="mt-4"
            onClick={() =>
              form("company", "Create company", { path: "account/company" })
            }
          >
            <Plus />
            New company
          </Button>
        </div>
      </div>
    );
  if (k === "notifications")
    return (
      <div className="panel">
        <div className="tools">
          <Button onClick={() => submit("notifications", {})}>
            <CheckCheck />
            Mark all read
          </Button>
        </div>
        <Grid
          rows={alerts.data || []}
          cols={["name", "date", "status"]}
          open={async (x) => {
            await submit("notifications", { id: x.id });
            go(x.target);
          }}
        />
      </div>
    );
  return (
    <div className="stack">
      <div className="panel pad">
        <h3>Connection status</h3>
        <Load state={state}>
          {(data) => (
            <>
              <Grid
                rows={Object.entries(data.services).map(
                  ([provider, status]) => ({ provider, status }),
                )}
              />
              <p className="sub">
                {data.failed_mail} failed emails · Gateway imports use files. No
                payment is initiated.
              </p>
            </>
          )}
        </Load>
      </div>
      <div className="between">
        <h3>Read-only API keys</h3>
        <Button
          onClick={() =>
            form("keys", "New API key", { path: "integrations/keys" })
          }
        >
          <Plus />
          Generate key
        </Button>
      </div>
      <Records kind="keys" />
    </div>
  );
}
