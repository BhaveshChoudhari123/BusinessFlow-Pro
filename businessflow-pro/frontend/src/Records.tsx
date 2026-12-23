import React, { useState } from "react";
import {
  Plus,
  Search,
  ChevronLeft,
  ChevronRight,
  Columns3,
  List,
  FileDown,
  Paperclip,
  Trash2,
  Mail,
  Printer,
} from "lucide-react";
import {
  useApp,
  Button,
  Load,
  Grid,
  api,
  useData,
  useDelay,
  label,
  Val,
  Status,
  base,
  cash,
  Busy,
  Row,
  Empty,
} from "./components/ui";
import {
  forms,
  options,
  states,
  stages,
  cols,
  singular,
  flow,
  can,
  title,
} from "./config";
const relations = {
  customer_id: "customers",
  product_id: "products",
  order_id: "orders",
  supplier_id: "suppliers",
  purchase_id: "purchases",
  settlement_id: "settlements",
  expected_id: "expected",
};
function Lookup({ kind, v, set, required }: any) {
  const [search, s] = useState("");
  const list = useData(
    kind + "?limit=100&q=" + encodeURIComponent(useDelay(search)),
  );
  const selected = useData(
    kind + "/" + v,
    !!v && !list.data?.rows.some((x) => x.id == v),
  );
  const rows: Row[] = list.data?.rows || [];
  const option = (x: Row) => (
    <option key={x.id} value={x.id}>
      {x.name}
      {x.sku ? " · " + x.sku + " (" + (x.stock - x.reserved) + " free)" : ""}
      {x.amount ? " · " + x.amount : ""}
    </option>
  );
  return (
    <>
      {(list.data?.total >= 100 || search) && (
        <input
          aria-label="Search records"
          value={search}
          placeholder="Search by name"
          onChange={(e) => s(e.target.value)}
        />
      )}
      <select
        required={required}
        value={v || ""}
        onChange={(e) =>
          set(
            e.target.value,
            rows.find((x) => x.id == e.target.value),
          )
        }
      >
        <option value="">
          {list.isPending
            ? "Loading…"
            : !rows.length
              ? "No records found"
              : "Select…"}
        </option>
        {selected.data &&
          !rows.some((x) => x.id == v) &&
          option(selected.data.record)}
        {rows.map(option)}
      </select>
    </>
  );
}
const nums =
  "amount price cost tax stock reorder lead_days qty discount shipping gross commission refund deductions fees recovery loss tolerance days year_start delivery".split(
    " ",
  );
const zeros =
  "amount tax stock discount shipping commission fees deductions refund loss".split(
    " ",
  );
const hints: any = {
  name: "Name",
  owner: "Assigned to",
  price: "Selling price",
  cost: "Unit cost",
  current: "Current password",
  password: "New password",
  token: "Authenticator secret",
  code: "Six-digit code",
  alerts: "Email alerts",
  weekly: "Weekly digest",
  daily: "Daily digest",
  recovery: "New recovery",
  loss: "Confirmed loss to date",
  reference: "Order or invoice reference",
};
export function Editor({ spec }: { spec: any }) {
  const { me, submit, busy, close } = useApp();
  const { kind: k, initial = {}, path, method, items = [], edit } = spec;
  const [v, set] = useState<Row>(() =>
    Object.fromEntries(
      forms[k].split(" ").map((raw) => {
        const f = raw.replace("?", "");
        let def: any =
          choices(f)?.[0] ??
          (f === "date"
            ? me.day
            : f === "source" && k === "settlements"
              ? "Bank"
              : f === "qty"
                ? 1
                : f === "reorder"
                  ? 5
                  : f === "owner"
                    ? me.mid
                    : zeros.includes(f) && !raw.endsWith("?")
                      ? 0
                      : "");
        if (f === "category" && k === "products") def = "";
        return [f, initial[f] ?? initial.details?.[f] ?? def];
      }),
    ),
  );
  function choices(f: string) {
    return f === "status"
      ? states[k]
      : f === "category" && k === "products"
        ? null
        : f === "role" && k === "role"
          ? [...options.role, "Removed"]
          : options[f];
  }
  const [lines, put] = useState<Row[]>([{ qty: 1 }]);
  const [key] = useState(() => crypto.randomUUID());
  function update(i: number, data: Row) {
    put(lines.map((x, j) => (i === j ? { ...x, ...data } : x)));
  }
  const setField = (f: string, val: any) => set({ ...v, [f]: val });
  function onSave(e) {
    e.preventDefault();
    const body: Row = { ...v };
    if ("items" in body)
      body.items = lines.map(
        ({ product_id, qty, cost, expected_id, amount }) =>
          k === "allocate"
            ? { expected_id, amount }
            : { product_id, qty, cost },
      );
    if (k === "profile")
      body.preferences = {
        daily: !!v.daily,
        weekly: !!v.weekly,
        alerts: !!v.alerts,
      };
    if (k === "profile")
      for (const f of ["daily", "weekly", "alerts"]) delete body[f];
    if (k === "role") body.id = initial.id;
    if (k === "investigate" || k === "review") body.key = initial.key;
    if (k === "payments") {
      if (v.status === "Supplier payment") delete body.order_id;
      else delete body.purchase_id;
    }
    submit(path || k, body, method, key, k);
  }
  return (
    <form onSubmit={onSave} className="formgrid">
      {spec.hint && <p className="full notice">{spec.hint}</p>}
      {forms[k].split(" ").map((raw) => {
        const f = raw.replace("?", ""),
          val = v[f],
          opts = choices(f);
        const required =
          !raw.endsWith("?") ||
          (k === "payments" &&
            ((f === "purchase_id" && v.status === "Supplier payment") ||
              (f === "order_id" &&
                !["Supplier payment", "Other income"].includes(v.status))));
        if (
          (edit && k === "products" && f === "stock") ||
          (f === "owner" && me.role === "Employee") ||
          (k === "payments" && !required) ||
          (f === "discount" && me.role === "Employee")
        )
          return null;
        if (f === "items")
          return (
            <div className="full lines" key={f}>
              <div className="between">
                <strong>
                  {k === "allocate" ? "Allocate net amount" : "Products"}
                </strong>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => put([...lines, { qty: 1 }])}
                >
                  <Plus /> Add line
                </Button>
              </div>
              {lines.map((line, i) => {
                const id = k === "allocate" ? "expected_id" : "product_id",
                  qty = k === "allocate" ? "amount" : "qty";
                return (
                  <div className="item" key={i}>
                    <label>
                      {label(id)}
                      <Lookup
                        kind={relations[id]}
                        required
                        v={line[id]}
                        set={(value, obj) =>
                          update(i, {
                            [id]: value,
                            product: obj,
                            cost: obj?.cost,
                          })
                        }
                      />
                    </label>
                    <label>
                      {label(qty)}
                      <input
                        type="number"
                        required
                        min={qty === "qty" ? 1 : 0.01}
                        step={qty === "qty" ? 1 : 0.01}
                        value={line[qty] ?? ""}
                        onChange={(e) => update(i, { [qty]: e.target.value })}
                      />
                    </label>
                    {k === "purchases" && (
                      <label>
                        Cost
                        <input
                          type="number"
                          required
                          min="0"
                          step=".01"
                          value={line.cost ?? ""}
                          onChange={(e) => update(i, { cost: e.target.value })}
                        />
                      </label>
                    )}
                    {lines.length > 1 && (
                      <button
                        className="icon"
                        type="button"
                        aria-label="Remove line"
                        onClick={() => put(lines.filter((_, j) => i !== j))}
                      >
                        <Trash2 size={15} />
                      </button>
                    )}
                  </div>
                );
              })}
              {k === "orders" && (
                <Pricing
                  lines={lines}
                  form={v}
                  currency={me.company.settings.currency}
                />
              )}
            </div>
          );
        const text =
          (f === "name" && k === "note") ||
          [
            "notes",
            "description",
            "note",
            "address",
            "billing",
            "shipping",
          ].includes(f);
        const type = ["daily", "weekly", "alerts"].includes(f)
          ? "checkbox"
          : nums.includes(f)
            ? "number"
            : ["date", "due", "payment_date"].includes(f)
              ? "date"
              : ["password", "current"].includes(f)
                ? "password"
                : f === "email"
                  ? "email"
                  : "text";
        const props = {
          required,
          value: val,
          onChange: (e: any) => setField(f, e.target.value),
        };
        let name = hints[f] || label(f);
        if (f === "name")
          name =
            (
              {
                payments: "Transaction reference",
                expected: "Order reference",
                settlements: "Settlement ID",
                movements: "Reference or reason",
                note: "Comment",
                orders: "Order reference",
                purchases: "PO reference",
                keys: "Key name",
              } as Row
            )[k] || name;
        return (
          <label
            key={f}
            className={text ? "full" : type === "checkbox" ? "tick" : ""}
          >
            {name}
            {required ? " *" : ""}
            {relations[f] ? (
              <Lookup
                kind={relations[f]}
                required={required}
                v={val}
                set={(value) => setField(f, value)}
              />
            ) : f === "owner" || f === "member_id" ? (
              <select {...props}>
                <option value="">Unassigned</option>
                {me.team.map((x) => (
                  <option key={x.id} value={x.id}>
                    {x.name}
                  </option>
                ))}
              </select>
            ) : f === "item_id" ? (
              <select {...props}>
                <option value="">Select item</option>
                {items.map((x) => (
                  <option key={x.id} value={x.id}>
                    {x.name} · {x.qty - (x.returned ?? x.received ?? 0)}{" "}
                    remaining
                  </option>
                ))}
              </select>
            ) : opts ? (
              <select {...props}>
                {opts.map((v) => (
                  <option key={v}>{v}</option>
                ))}
              </select>
            ) : text ? (
              <textarea {...props} />
            ) : type === "checkbox" ? (
              <input
                type="checkbox"
                checked={!!val}
                onChange={(e) => setField(f, e.target.checked)}
              />
            ) : (
              <input
                {...props}
                type={type}
                min={type === "number" ? (f === "qty" ? 1 : 0) : undefined}
                step={
                  [
                    "qty",
                    "stock",
                    "reorder",
                    "lead_days",
                    "days",
                    "year_start",
                  ].includes(f)
                    ? 1
                    : 0.01
                }
                minLength={type === "password" ? 10 : undefined}
                placeholder={
                  ["source", "destination"].includes(f) && k === "movements"
                    ? "Main"
                    : !required
                      ? "Optional"
                      : ""
                }
              />
            )}
          </label>
        );
      })}
      <footer className="full">
        <Button variant="outline" type="button" onClick={close}>
          Cancel
        </Button>
        <Button disabled={busy}>
          {busy ? <Busy /> : spec.submit || "Save"}
        </Button>
      </footer>
    </form>
  );
}
export function Upload({ kind, id }: any) {
  const { submit } = useApp();
  return (
    <label className="btn outlineBtn">
      <Paperclip />
      Attach file
      <input
        hidden
        type="file"
        accept=".jpg,.jpeg,.png,.pdf"
        onChange={(e) => {
          if (e.target.files?.length) {
            let body = new FormData();
            body.append("file", e.target.files[0]);
            submit(
              "files/" + kind + "/" + id,
              body,
              undefined,
              undefined,
              "upload",
            );
          }
        }}
      />
    </label>
  );
}
export function Details({ kind: k, id }: any) {
  const { me, form, confirm, open, submit } = useApp();
  const state = useData(k + "/" + id);
  const write = can(me.role, k, true),
    staff = me.role === "Employee";
  return (
    <Load state={state}>
      {({ record: x, files, ...related }) => {
        const path = k + "/" + id + "/";
        const stage = (s: string) => (
          <Button
            key={s}
            variant={s === "Cancelled" ? "destructive" : "default"}
            onClick={() =>
              confirm("Change status to " + s + "?", path + "stage", {
                status: s,
              })
            }
          >
            {s === "Cancelled" ? "Cancel order" : "Move to " + s}
          </Button>
        );
        const action = (a: string, text: string, items?: any) => (
          <Button
            variant="outline"
            onClick={() =>
              form(a, text, {
                path: path + a,
                items,
                initial: a === "terms" ? x : {},
              })
            }
          >
            {text}
          </Button>
        );
        const doc = base + "documents/" + k + "/" + id;
        const editable =
          [
            "customers",
            "leads",
            "products",
            "suppliers",
            "tasks",
            "employees",
            "departments",
            "expenses",
          ].includes(k) &&
          write &&
          (!staff || k === "customers") &&
          x.status !== "Archived" &&
          (k !== "expenses" || x.status === "Draft");
        return (
          <>
            <div className="actions">
              {editable && (
                <Button
                  onClick={() =>
                    form(k, "Edit " + singular[k], {
                      initial: x,
                      edit: true,
                      path: k + "/" + id,
                      method: "PATCH",
                    })
                  }
                >
                  Edit
                </Button>
              )}
              {editable && !staff && k !== "expenses" && (
                <Button
                  variant="outline"
                  onClick={() =>
                    confirm("Archive this record?", path + "archive", {})
                  }
                >
                  Archive
                </Button>
              )}
              {["orders", "invoices"].includes(k) && (
                <>
                  <Button asChild variant="outline">
                    <a href={doc} download>
                      <FileDown />
                      PDF
                    </a>
                  </Button>
                  <Button asChild variant="outline">
                    <a href={doc} target="_blank" rel="noreferrer">
                      <Printer />
                      Print view
                    </a>
                  </Button>
                </>
              )}
              {k === "invoices" && write && (
                <Button
                  onClick={() =>
                    confirm(
                      "Queue invoice email to the customer?",
                      path + "email",
                      {},
                    )
                  }
                >
                  <Mail />
                  Email
                </Button>
              )}
              {k === "orders" && write && !staff && (
                <>
                  {flow.slice(0, -1).includes(x.status) &&
                    stage(flow[flow.indexOf(x.status) + 1])}
                  {flow.slice(0, -2).includes(x.status) && stage("Cancelled")}
                  {["Delivered", "Partially Returned"].includes(x.status) &&
                    action("return", "Accept returned goods", related.items)}
                </>
              )}
              {["orders", "invoices", "purchases"].includes(k) &&
                can(me.role, "payments", true) && (
                  <Button
                    variant="outline"
                    onClick={() =>
                      form("payments", "Record payment", {
                        initial:
                          k === "purchases"
                            ? { purchase_id: id, status: "Supplier payment" }
                            : {
                                order_id: x.order_id || id,
                                amount:
                                  x.balance ??
                                  related.invoices?.[0]?.balance ??
                                  "",
                                method: x.method,
                              },
                      })
                    }
                  >
                    Record payment
                  </Button>
                )}
              {k === "purchases" && write && (
                <>
                  {x.status === "Draft" && stage("Submitted")}
                  {x.status === "Submitted" && stage("Approved")}
                  {["Approved", "Partially Received"].includes(x.status) &&
                    action("receive", "Receive goods", related.purchase_items)}
                  {["Draft", "Submitted", "Approved"].includes(x.status) &&
                    stage("Cancelled")}
                </>
              )}
              {write && k === "products" && (
                <Button
                  onClick={() =>
                    form("movements", "Move stock", {
                      initial: { product_id: id },
                    })
                  }
                >
                  Move stock
                </Button>
              )}
              {k === "leads" && write && !x.customer_id && (
                <Button
                  onClick={() =>
                    confirm("Create customer from lead?", path + "convert", {})
                  }
                >
                  Convert to customer
                </Button>
              )}
              {k === "expenses" && write && x.status === "Draft" && (
                <Button
                  onClick={() =>
                    confirm("Approve and post expense?", path + "approve", {})
                  }
                >
                  Approve
                </Button>
              )}
              {k === "expected" && write && action("terms", "Adjust terms")}
              {k === "imports" && (
                <Button asChild>
                  <a href={base + path + "errors"}>Error report</a>
                </Button>
              )}
              {k === "keys" && x.status === "Active" && (
                <Button
                  variant="destructive"
                  onClick={() =>
                    confirm("Revoke this API key?", "integrations/keys", { id })
                  }
                >
                  Revoke key
                </Button>
              )}
              {write &&
                ["tasks", "customers", "cases", "leads"].includes(k) &&
                action("note", "Add comment")}
              {write &&
                [
                  "tasks",
                  "expenses",
                  "products",
                  "cases",
                  "customers",
                  "purchases",
                ].includes(k) && <Upload kind={k} id={id} />}
            </div>
            {k === "tasks" && write && (
              <label className="mb-3">
                Task status
                <select
                  value={x.status}
                  onChange={(e) =>
                    submit(path + "stage", { status: e.target.value })
                  }
                >
                  {stages.tasks.map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
            )}
            <div className="details">
              {Object.entries({ ...x, ...x.details })
                .filter(
                  ([f, v]) =>
                    f !== "details" && v != null && v !== "" && f !== "errors",
                )
                .map(([f, v]) => (
                  <div key={f}>
                    <small>{label(f)}</small>
                    <strong>
                      <Val k={f} v={v} />
                    </strong>
                  </div>
                ))}
            </div>
            {files.map((f) => (
              <a
                key={f.id}
                href={base + "files/" + f.id}
                target="_blank"
                rel="noreferrer"
                className="link"
              >
                {f.mime.startsWith("image") && (
                  <img className="thumb" src={base + "files/" + f.id} />
                )}
                {f.name}
              </a>
            ))}
            {Object.entries(related).map(
              ([group, rows]: any) =>
                !!rows.length && (
                  <section className="block" key={group}>
                    <h3>{label(group)}</h3>
                    <Grid
                      rows={rows}
                      cols={
                        (
                          {
                            items: [
                              "name",
                              "qty",
                              "price",
                              "discount",
                              "tax",
                              "amount",
                              "returned",
                            ],
                            history: ["name", "created_at"],
                            notes: ["name", "author", "date"],
                            purchase_items: ["name", "cost", "qty", "received"],
                            bins: ["name", "qty"],
                            receipts: ["name", "qty", "amount", "date"],
                            returns: ["name", "qty", "amount", "condition"],
                            recoveries: ["name", "amount", "date"],
                          } as Row
                        )[group] ||
                        cols[group]
                          ?.split(" ")
                          .filter((f) => !(staff && f === "payment_status"))
                      }
                      open={
                        cols[group] && can(me.role, group)
                          ? (x) => open(group, x)
                          : undefined
                      }
                    />
                  </section>
                ),
            )}
          </>
        );
      }}
    </Load>
  );
}
export function Records({ kind: k }: { kind: string }) {
  const { me, form, open, submit, range } = useApp();
  const [q, set] = useState(""),
    [page, p] = useState(1),
    [sort, s] = useState("id"),
    [desc, toggle] = useState(true),
    [filter, filterBy] = useState(""),
    [board, b] = useState(k === "leads"),
    [dates, setDates] = useState(false);
  const limit = board ? 100 : 15;
  const list = useData(
    k +
      "?q=" +
      encodeURIComponent(useDelay(q)) +
      "&sort=" +
      sort +
      "&desc=" +
      desc +
      "&page=" +
      page +
      "&limit=" +
      limit +
      "&status=" +
      encodeURIComponent(filter) +
      (dates ? "&" + range : ""),
  );
  const columns = cols[k]
    .split(" ")
    .filter((f) => !(me.role === "Employee" && f === "payment_status"));
  const create =
    singular[k] &&
    can(me.role, k, true) &&
    !(me.role === "Employee" && k === "tasks");
  const stagesList = stages[k];
  return (
    <section className="panel">
      <div className="tools">
        <label className="search">
          <Search size={16} />
          <input
            aria-label={"Search " + title(k)}
            placeholder={"Search " + title(k).toLowerCase()}
            value={q}
            onChange={(e) => {
              set(e.target.value);
              p(1);
            }}
          />
        </label>
        <input
          aria-label="Status filter"
          className="smallinput"
          placeholder="Exact status"
          value={filter}
          onChange={(e) => {
            filterBy(e.target.value);
            p(1);
          }}
        />
        <label className="tick">
          <input
            type="checkbox"
            checked={dates}
            onChange={(e) => {
              setDates(e.target.checked);
              p(1);
            }}
          />
          Use date range
        </label>
        {stagesList && (
          <Button
            variant="outline"
            onClick={() => {
              b(!board);
              p(1);
            }}
          >
            {board ? (
              <>
                <List />
                Table
              </>
            ) : (
              <>
                <Columns3 />
                Board
              </>
            )}
          </Button>
        )}
        {create && (
          <Button
            className="ml-auto"
            onClick={() => form(k, "New " + singular[k])}
          >
            <Plus />
            New {singular[k]}
          </Button>
        )}
      </div>
      <Load state={list}>
        {(data) => (
          <>
            {board ? (
              <div className="kanban">
                {stagesList.map((stage) => (
                  <div
                    key={stage}
                    onDragOver={(e) => e.preventDefault()}
                    onDrop={(e) => {
                      const id = e.dataTransfer.getData("text");
                      if (data.rows.some((x) => String(x.id) === id))
                        submit(k + "/" + id + "/stage", { status: stage });
                    }}
                  >
                    <h3>
                      {stage} ·{" "}
                      {data.rows.filter((x) => x.status === stage).length}
                    </h3>
                    {data.rows
                      .filter((x) => x.status === stage)
                      .map((x) => (
                        <article
                          draggable
                          onDragStart={(e) =>
                            e.dataTransfer.setData("text", String(x.id))
                          }
                          key={x.id}
                        >
                          <button onClick={() => open(k, x)}>{x.name}</button>
                          <Status v={x.details.priority} />
                          <p>
                            {x.due || "No due date"}{" "}
                            {x.amount &&
                              cash(x.amount, me.company.settings.currency)}
                          </p>
                          <select
                            aria-label="Stage"
                            value={stage}
                            onChange={(e) =>
                              submit(k + "/" + x.id + "/stage", {
                                status: e.target.value,
                              })
                            }
                          >
                            {stagesList.map((v) => (
                              <option key={v}>{v}</option>
                            ))}
                          </select>
                        </article>
                      ))}
                  </div>
                ))}
              </div>
            ) : (
              <Grid
                rows={data.rows}
                cols={columns}
                open={(x) => open(k, x)}
                sort={(f) => {
                  s(f);
                  toggle(!desc);
                  p(1);
                }}
              />
            )}
            <div className="between pagination">
              <small>
                {data.total} records · Page {page} of{" "}
                {Math.max(1, Math.ceil(data.total / limit))}
              </small>
              <div>
                <button
                  className="icon"
                  aria-label="Previous"
                  disabled={page === 1}
                  onClick={() => p(page - 1)}
                >
                  <ChevronLeft />
                </button>
                <button
                  className="icon"
                  aria-label="Next"
                  disabled={page * limit >= data.total}
                  onClick={() => p(page + 1)}
                >
                  <ChevronRight />
                </button>
              </div>
            </div>
          </>
        )}
      </Load>
    </section>
  );
}

// Integer minor units mirror the server's cumulative discount allocation.
export function pricing(lines: Row[], discount: string, shipping: string) {
  const minor = (v: any) => {
    const s = String(v || 0);
    return /^\d+(\.\d{0,2})?$/.test(s)
      ? BigInt(s.split(".")[0]) * 100n +
          BigInt((s.split(".")[1] || "").padEnd(2, "0"))
      : 0n;
  };
  const round = (n: bigint, d: bigint) => (n + d / 2n) / d;
  const parts = lines.map(
    (x) =>
      minor(x.product?.price) *
      (/^\d+$/.test(String(x.qty)) ? BigInt(x.qty) : 0n),
  );
  const base = parts.reduce((a, x) => a + x, 0n),
    disc = minor(discount);
  if (!base || disc > base) return null;
  let cumulative = 0n,
    used = 0n,
    tax = 0n;
  parts.forEach((value, i) => {
    cumulative += value;
    const total = round(cumulative * disc, base);
    tax += round(
      (value - (total - used)) * minor(lines[i].product?.tax),
      10000n,
    );
    used = total;
  });
  return [base, tax, base - disc + tax + minor(shipping)];
}
function Pricing({ lines, form, currency }: any) {
  const values = pricing(lines, form.discount, form.shipping);
  return values ? (
    <p className="notice">
      {values
        .map(
          (v, i) =>
            ["Subtotal", "Tax", "Total"][i] +
            " " +
            cash(Number(v) / 100, currency),
        )
        .join(" · ")}
    </p>
  ) : (
    <p className="sub">Select items and check the discount for a total.</p>
  );
}
