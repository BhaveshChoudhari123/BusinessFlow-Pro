import React, { useState, useEffect, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  NavLink,
  useLocation,
  useNavigate,
} from "react-router-dom";
import { QueryClientProvider, useQuery } from "@tanstack/react-query";
import {
  Menu,
  PanelLeft,
  Search,
  Building2,
  ChevronDown,
  Moon,
  Sun,
  LogOut,
  Plus,
  Bell,
  Sparkles,
  CalendarDays,
  ChevronRight,
  ArrowRight,
  CheckCircle,
  AlertCircle,
  X,
} from "lucide-react";
import { motion } from "framer-motion";
import {
  api,
  base,
  client,
  useData,
  useDelay,
  Button,
  Modal,
  Load,
  AppCtx,
  Grid,
  Row,
} from "./components/ui";
import { Auth, Brand } from "./Auth";
import { groups, title, can, pages, singular } from "./config";
import { Editor, Details, Records } from "./Records";
import { Management, Reports, Imports } from "./Manage";
import "@fontsource-variable/inter/index.css";
import "./style.css";
const Dashboard = lazy(() => import("./Dashboard"));
const Intel = (name: string) =>
  lazy(() =>
    import("./Intelligence").then((m) => ({
      default: m[name] as React.ComponentType<any>,
    })),
  );
const mods: any = {
  dashboard: Dashboard,
  analytics: Dashboard,
  finance: Dashboard,
  reconciliation: Intel("Reconciliation"),
  leakage: Intel("Reconciliation"),
  forecast: Intel("Forecast"),
  anomalies: Intel("Anomalies"),
  assistant: Intel("Assistant"),
  reports: Reports,
  imports: Imports,
  team: Management,
  notifications: Management,
  profile: Management,
  settings: Management,
  integrations: Management,
};
function offset(iso, n) {
  const d = new Date(iso + "T12:00:00Z");
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}
function ranges(d: string) {
  const first = d.slice(0, 8) + "01",
    last = offset(first, -1),
    y = offset(d, -1);
  return {
    "Last 30 days": [offset(d, -29), d],
    Today: [d, d],
    Yesterday: [y, y],
    "Last 7 days": [offset(d, -6), d],
    "This month": [first, d],
    "Last month": [last.slice(0, 8) + "01", last],
    "This year": [d.slice(0, 4) + "-01-01", d],
  };
}
function Global({ me, open, go }) {
  const [q, set] = useState(""),
    query = useDelay(q);
  return (
    <>
      <input
        autoFocus
        placeholder="Search pages and records"
        value={q}
        onChange={(e) => set(e.target.value)}
      />
      <div className="results">
        {pages
          .filter(
            (x) =>
              can(me.role, x[0]) &&
              x[1].toLowerCase().includes(query.toLowerCase()),
          )
          .map(([k, label, I]) => (
            <button key={k} onClick={() => go(k)}>
              <I />
              {label}
              <ChevronRight />
            </button>
          ))}
        {query &&
          [
            "customers",
            "products",
            "orders",
            "invoices",
            "tasks",
            "suppliers",
            "leads",
          ]
            .filter((k) => can(me.role, k))
            .map((k) => <Matches key={k} kind={k} q={query} open={open} />)}
      </div>
    </>
  );
}
function Matches({ kind, q, open }) {
  const list = useData(kind + "?limit=4&q=" + encodeURIComponent(q));
  return (
    <>
      {list.data?.rows.map((x) => (
        <button key={x.id} onClick={() => open(kind, x)}>
          {title(kind)} · {x.name}
          <ChevronRight />
        </button>
      ))}
    </>
  );
}
function Workspace({ me }) {
  const navigate = useNavigate(),
    location = useLocation(),
    slug = location.pathname.slice(1);
  const role = me.role;
  const k = pages.find((x) => x[0] === slug && can(role, slug))
    ? slug
    : "dashboard";
  const [modal, setModal] = useState<any>(null),
    [toast, setToast] = useState<any>(null),
    [busy, b] = useState(false),
    [mobile, m] = useState(false),
    [collapsed, c] = useState(false);
  const [dark, theme] = useState(localStorage.theme === "dark");
  const presets = ranges(me.day);
  const [[a, z, period], filter] = useState([
    ...presets["Last 30 days"],
    "Last 30 days",
  ]);
  const range = "start=" + a + "&end=" + z;
  const alerts = useQuery({
    queryKey: ["data", "notifications"],
    queryFn: () => api("notifications"),
    refetchInterval: 60000,
  });
  const unread = alerts.data?.filter((x) => x.status === "Unread").length;
  function go(dest: string) {
    close();
    m(false);
    navigate("/" + dest);
    window.scrollTo(0, 0);
  }
  function dates(start, end, name = "Custom") {
    filter([start, end, name]);
    close();
  }
  const close = () => setModal(null);
  const form = (kind, title, rest = {}) =>
    setModal({ type: "form", kind, title, ...rest });
  const open = (kind, x) =>
    setModal({ type: "record", kind, id: x.id, title: x.name || title(kind) });
  const confirm = (title, path, body) =>
    setModal({ type: "confirm", title, path, body });
  const notify = (message, error = false) => setToast({ message, error });
  useEffect(() => {
    let t = setTimeout(() => setToast(null), 4800);
    return () => clearTimeout(t);
  }, [toast]);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.theme = dark ? "dark" : "light";
  }, [dark]);
  useEffect(() => {
    function hot(e) {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        setModal({ type: "search", title: "Search workspace" });
      }
    }
    window.addEventListener("keydown", hot);
    return () => window.removeEventListener("keydown", hot);
  }, []);
  async function submit(path, body, method?, key?, action?) {
    if (busy) return;
    b(true);
    try {
      const result = await api(path, body, method, key || crypto.randomUUID());
      if (
        [
          "logout",
          "company",
          "switch",
          "password",
          "deactivate",
          "disable-otp",
          "otp",
        ].includes(path.split("/")[1])
      ) {
        window.location.assign("/");
        return;
      }
      if (action === "setup") {
        form("otp", "Confirm authenticator", {
          hint:
            "Enter this secret into your authenticator app, then enter the current code. " +
            result.secret,
          initial: { token: result.secret },
          path: "account/otp",
        });
        return;
      }
      if (result.key) {
        setModal({
          title: "Copy your key now",
          type: "secret",
          secret: result.key,
        });
      } else if (action !== "upload") close();
      if (action !== "chat")
        notify(path.endsWith("email") ? "Email queued" : "Saved");
      await client.invalidateQueries();
    } catch (e: any) {
      notify(e.message, true);
    } finally {
      b(false);
    }
  }
  const active = mods[k] || Records,
    Page = active;
  const info =
    (
      {
        dashboard: "Business overview",
        leakage: "Revenue leakage",
        assistant: "Flow AI",
      } as Row
    )[k] || title(k);
  return (
    <AppCtx.Provider
      value={{
        me,
        go,
        open,
        form,
        submit,
        confirm,
        alerts,
        notify,
        busy,
        range,
        dates,
        close,
      }}
    >
      <div
        className={
          "shell " + (collapsed ? "collapsed " : "") + (mobile ? "mobile" : "")
        }
      >
        {mobile && (
          <button
            className="scrim"
            aria-label="Close navigation"
            onClick={() => m(false)}
          />
        )}
        <aside className="sidebar">
          <Brand />
          <nav>
            {groups.map(
              ([name, ...entries]) =>
                entries.some((x) => can(role, x[0])) && (
                  <section key={name}>
                    <h4>{name}</h4>
                    {entries
                      .filter((x) => can(role, x[0]))
                      .map(([id, label, I]) => (
                        <NavLink
                          key={id}
                          to={"/" + id}
                          className={k === id ? "active" : ""}
                          title={label}
                          onClick={() => {
                            m(false);
                            window.scrollTo(0, 0);
                          }}
                        >
                          <I />
                          <span>{label}</span>
                        </NavLink>
                      ))}
                  </section>
                ),
            )}
          </nav>
          <div className="user">
            <button onClick={() => go("profile")} title="My profile">
              {me.photo ? (
                <img src={base + "avatar"} alt="" />
              ) : (
                <i>{me.user.name.slice(0, 1)}</i>
              )}
              <span>
                {me.user.name}
                <small>{role}</small>
              </span>
            </button>
            <button
              className="icon"
              title="Sign out"
              onClick={() => submit("account/logout", {})}
            >
              <LogOut />
            </button>
          </div>
        </aside>
        <div className="work">
          <header>
            <button
              className="icon desk"
              title="Toggle sidebar"
              onClick={() => c(!collapsed)}
            >
              <PanelLeft />
            </button>
            <button
              className="icon mobileOnly"
              aria-label="Open navigation"
              onClick={() => m(true)}
            >
              <Menu />
            </button>
            <button
              className="company"
              onClick={() =>
                setModal({ type: "companies", title: "Your companies" })
              }
            >
              <Building2 />
              <span>{me.company.name}</span>
              <ChevronDown size={14} />
            </button>
            <button
              className="global"
              aria-label="Global search"
              onClick={() =>
                setModal({ type: "search", title: "Search workspace" })
              }
            >
              <Search size={17} />
              <span>Search workspace…</span>
              <kbd>Ctrl K</kbd>
            </button>
            <button
              className="icon"
              title="Switch theme"
              onClick={() => theme(!dark)}
            >
              {dark ? <Sun /> : <Moon />}
            </button>
            <button
              className="icon bell"
              title="Notifications"
              onClick={() => go("notifications")}
            >
              <Bell />
              {!!unread && <i />}
            </button>
            <button
              className="aiBtn"
              title="Flow AI"
              onClick={() => go("assistant")}
            >
              <Sparkles size={16} />
              <span>Flow AI</span>
            </button>
          </header>
          <main className="content">
            <div className="pageTop">
              <div>
                <h1>{info}</h1>
                <p className="sub">
                  {k === "dashboard"
                    ? "A snapshot of your business performance."
                    : k === "leakage"
                      ? "Review shortfalls before recording losses."
                      : me.company.name + "  /  " + title(k)}
                  {me.company.demo && <span className="demo">Demo</span>}
                </p>
              </div>
              <div className="actions">
                <Button
                  variant="outline"
                  onClick={() =>
                    setModal({ type: "date", title: "Choose date range" })
                  }
                >
                  <CalendarDays />
                  {period}
                  <ChevronDown />
                </Button>
                <Button
                  onClick={() => setModal({ type: "add", title: "Quick add" })}
                >
                  <Plus />
                  Quick add
                </Button>
              </div>
            </div>
            <ErrorBox key={k}>
              <Suspense fallback={<div className="skeleton" />}>
                <motion.div
                  initial={{ opacity: 0.6, y: 3 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.16 }}
                >
                  <Page kind={k} />
                </motion.div>
              </Suspense>
            </ErrorBox>
          </main>
        </div>
      </div>
      {modal && (
        <Modal
          key={modal.type + modal.kind}
          title={modal.title}
          close={close}
          wide={["record", "form"].includes(modal.type)}
        >
          {modal.type === "form" && <Editor spec={modal} />}
          {modal.type === "record" && (
            <Details kind={modal.kind} id={modal.id} />
          )}
          {modal.type === "secret" && (
            <p className="notice break-all">{modal.secret}</p>
          )}
          {modal.type === "confirm" && (
            <div className="actions">
              <Button variant="outline" onClick={close}>
                Cancel
              </Button>
              <Button
                disabled={busy}
                onClick={() => submit(modal.path, modal.body)}
              >
                Confirm
              </Button>
            </div>
          )}
          {modal.type === "search" && <Global {...{ me, go, open }} />}
          {modal.type === "companies" && (
            <>
              <Grid
                rows={me.companies}
                cols={["name", "role"]}
                open={(x) => submit("account/switch", { id: x.id })}
              />
              <Button
                className="mt-4"
                onClick={() =>
                  form("company", "New company", { path: "account/company" })
                }
              >
                New company
              </Button>
            </>
          )}
          {modal.type === "add" && (
            <div className="results">
              {pages
                .filter(
                  ([id]) =>
                    singular[id] &&
                    can(role, id, true) &&
                    !(id === "tasks" && role === "Employee"),
                )
                .map(([id, n, I]) => (
                  <button
                    key={id}
                    onClick={() => form(id, "New " + singular[id])}
                  >
                    <I />
                    New {singular[id]}
                    <ArrowRight />
                  </button>
                ))}
            </div>
          )}
          {modal.type === "date" && (
            <>
              <div className="presets">
                {Object.entries(presets).map(([n, [s, e]]) => (
                  <Button
                    key={n}
                    variant={period === n ? "default" : "outline"}
                    onClick={() => dates(s, e, n)}
                  >
                    {n}
                  </Button>
                ))}
              </div>
              <form
                className="formgrid mt-5"
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  if (String(f.get("start")) > String(f.get("end")))
                    notify("Check date order", true);
                  else dates(f.get("start"), f.get("end"));
                }}
              >
                <label>
                  From
                  <input type="date" required name="start" defaultValue={a} />
                </label>
                <label>
                  To
                  <input type="date" required name="end" defaultValue={z} />
                </label>
                <Button>Apply range</Button>
              </form>
            </>
          )}
        </Modal>
      )}
      {toast && (
        <div role="status" className={"toast " + (toast.error ? "err" : "")}>
          {toast.error ? <AlertCircle /> : <CheckCircle />}
          {toast.message}
        </div>
      )}
    </AppCtx.Provider>
  );
}
class ErrorBox extends React.Component<any, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <div className="empty">
        Unable to show this view.
        <Button onClick={() => window.location.reload()}>Reload</Button>
      </div>
    ) : (
      this.props.children
    );
  }
}
function App() {
  const me = useQuery({
    queryKey: ["me"],
    queryFn: async () => {
      try {
        return await api("auth/session");
      } catch (e: any) {
        if (e.status === 401) return null;
        throw e;
      }
    },
  });
  if (me.isPending) return <div className="skeleton" />;
  if (me.isError) return <Load state={me}>{() => null}</Load>;
  if (!me.data || location.hash.match(/^#(invite|reset|verify)=/))
    return <Auth />;
  return <Workspace me={me.data} />;
}
createRoot(document.getElementById("root")!).render(
  <ErrorBox>
    <QueryClientProvider client={client}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </ErrorBox>,
);
