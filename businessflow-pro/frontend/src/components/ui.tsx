import React, { useState, useEffect, useContext, createContext } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Slot } from "@radix-ui/react-slot";
import { cva } from "class-variance-authority";
import { twMerge } from "tailwind-merge";
import { clsx } from "clsx";
import {
  X,
  ArrowUpDown,
  Inbox,
  AlertTriangle,
  LoaderCircle,
} from "lucide-react";
import {
  flexRender,
  getCoreRowModel,
  getSortedRowModel,
  useReactTable,
} from "@tanstack/react-table";
import { QueryClient, useQuery } from "@tanstack/react-query";
export const client = new QueryClient({
  defaultOptions: {
    queries: { retry: false, refetchOnWindowFocus: false, staleTime: 10000 },
  },
});
export const AppCtx = createContext<any>({});
export const useApp = () => useContext(AppCtx);
export type Row = Record<string, any>;
export const base = "/api/v1/";
export async function api(
  path: string,
  body?: any,
  method?: string,
  key?: string,
) {
  const upload = body instanceof FormData;
  const company = (client.getQueryData(["me"]) as any)?.company?.id;
  const res = await fetch(base + path, {
    method: method || (body ? "POST" : "GET"),
    headers: {
      "X-Flow": "1",
      ...(company ? { "X-Workspace": String(company) } : {}),
      ...(!upload && body ? { "Content-Type": "application/json" } : {}),
      ...(key ? { "Idempotency-Key": key } : {}),
    },
    body: upload ? body : JSON.stringify(body),
  });
  if (res.status === 401 && !path.startsWith("auth/"))
    client.setQueryData(["me"], null);
  const data = await res
    .json()
    .catch(() => ({ detail: "Unexpected server response" }));
  if (!res.ok)
    throw Object.assign(new Error(data.detail || "Request failed"), {
      status: res.status,
    });
  return data;
}
export function useData(path: string, enabled = true) {
  return useQuery<any>({
    queryKey: ["data", path],
    queryFn: () => api(path),
    enabled: !!path && enabled,
  });
}
export function useDelay(v: string) {
  const [s, set] = useState(v);
  useEffect(() => {
    let t = setTimeout(() => set(v), 260);
    return () => clearTimeout(t);
  }, [v]);
  return s;
}
export const label = (s: string) =>
  (
    ({
      id: "ID",
      sku: "SKU",
      gstin: "GSTIN",
      tax: "Tax",
      owner: "Assigned to",
      qty: "Quantity",
      reorder: "Reorder level",
      name: "Name",
      amount: "Amount",
      at_risk: "Revenue at risk",
      low_stock: "Low stock",
      growth: "Revenue growth",
      cogs: "Cost of goods sold",
      paid: "Paid",
      gross: "Gross amount",
      days: "Date tolerance (days)",
      tolerance: "Amount tolerance",
      year_start: "Financial year start month",
      member_id: "Team member",
      item_id: "Line item",
      ai: "Flow AI",
    }) as Row
  )[s] ||
  s
    .replace(/_id$/, "")
    .replaceAll("_", " ")
    .replaceAll("-", " ")
    .replace(/^./, (c) => c.toUpperCase());
export const moneyKeys =
  "revenue expenses profit amount gross fees commission cost price tax discount shipping balance paid returned refunded expected actual difference risk recovered loss pending inventory_value payable cogs gross_profit operating_profit collections returns refunds income_taxes cash_flow other_income gross_sales net_sales discounts subtotal received".split(
    " ",
  );
export function cash(v: any, currency = "INR", compact = false) {
  if (v == null) return "—";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: compact ? 0 : 2,
    minimumFractionDigits: 0,
  }).format(Number(v));
}
export const number = (v: any) =>
  Number(v).toLocaleString("en-IN", { maximumFractionDigits: 2 });
export function Status({ v }: { v: any }) {
  return (
    <span
      className={
        "badge " +
        (/^(Delivered|Paid|Active|Received|Matched|Resolved|Won|Approved|Completed|Low|Resellable)$/i.test(
          v,
        )
          ? "good"
          : /cancel|overdue|critical|loss|high|missing|short|duplicate|urgent|failed|refund|damage/i.test(
                v,
              )
            ? "bad"
            : /open|pend|partial|review|draft|medium|limited/i.test(v)
              ? "warn"
              : "info")
      }
    >
      {v}
    </span>
  );
}
export function Val({ k, v }: { k: string; v: any }) {
  const { me } = useApp();
  if (v == null || v === "") return <>—</>;
  if (k === "owner" || (k === "actor" && false))
    return <>{me.team.find((x) => x.id === v)?.name || "—"}</>;
  if (
    ["status", "payment_status", "priority", "confidence", "role"].includes(
      k,
    ) ||
    (k === "risk" && isNaN(Number(v)))
  )
    return <Status v={v} />;
  if (moneyKeys.includes(k) && !isNaN(Number(v)))
    return <>{cash(v, me?.company?.settings.currency)}</>;
  return <>{typeof v === "object" ? JSON.stringify(v) : String(v)}</>;
}
const styles = cva("btn", {
  variants: {
    variant: {
      default: "primary",
      outline: "outlineBtn",
      ghost: "ghost",
      destructive: "danger",
    },
  },
  defaultVariants: { variant: "default" },
});
export function Button({
  asChild,
  variant,
  className,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  asChild?: boolean;
  variant?: "outline" | "ghost" | "default" | "destructive";
}) {
  const Component = asChild ? Slot : "button";
  return (
    <Component
      className={twMerge(clsx(styles({ variant }), className))}
      {...props}
    />
  );
}
export function Load({ state, children }: { state: any; children: any }) {
  if (state.isError)
    return (
      <div className="empty">
        <AlertTriangle />
        {state.error.message}
        <Button variant="outline" onClick={() => state.refetch()}>
          Try again
        </Button>
      </div>
    );
  if (state.isPending) return <div aria-label="Loading" className="skeleton" />;
  return <>{children(state.data)}</>;
}
export function Empty({ text = "No records yet" }: { text?: string }) {
  return (
    <div className="empty">
      <Inbox size={26} />
      {text}
    </div>
  );
}
export function Modal({
  title,
  close,
  children,
  wide = false,
}: {
  title: string;
  close: () => void;
  children: React.ReactNode;
  wide?: boolean;
}) {
  return (
    <Dialog.Root
      open
      onOpenChange={(v) => {
        if (!v) close();
      }}
    >
      <Dialog.Portal>
        <Dialog.Overlay className="overlay" />
        <Dialog.Content
          aria-describedby={undefined}
          className={"modal " + (wide ? "wide" : "")}
        >
          <div className="between mb-5">
            <Dialog.Title>{title}</Dialog.Title>
            <Dialog.Close aria-label="Close" className="icon">
              <X size={18} />
            </Dialog.Close>
          </div>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
export function Grid({
  rows,
  cols,
  open,
  sort,
  action,
}: {
  rows: Row[];
  cols?: string[];
  open?: (x: Row) => void;
  sort?: (s: string) => void;
  action?: (x: Row) => React.ReactNode;
}) {
  const keys =
    cols ||
    Object.keys(rows[0] || {}).filter((k) => typeof rows[0][k] !== "object");
  const columns = React.useMemo(
    () =>
      keys.map((k) => ({
        accessorKey: k,
        header: label(k),
        cell: ({ row }: any) => (
          <Val k={k} v={row.original[k] ?? row.original.details?.[k]} />
        ),
      })),
    [keys.join()],
  );
  const t = useReactTable({
    data: rows,
    columns,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    manualSorting: !!sort,
  });
  if (!rows.length) return <Empty />;
  return (
    <div className="scroll">
      <table>
        <thead>
          {t.getHeaderGroups().map((g) => (
            <tr key={g.id}>
              {g.headers.map((h) => (
                <th key={h.id}>
                  <button
                    onClick={
                      sort
                        ? () => sort(h.id)
                        : h.column.getToggleSortingHandler()
                    }
                  >
                    {label(h.id)} <ArrowUpDown size={11} />
                  </button>
                </th>
              ))}
              {action && <th>Action</th>}
            </tr>
          ))}
        </thead>
        <tbody>
          {t.getRowModel().rows.map((row) => (
            <tr
              key={row.id}
              tabIndex={open ? 0 : undefined}
              className={open ? "selectable" : ""}
              onClick={() => open?.(row.original)}
              onKeyDown={(e) => {
                if (e.key === "Enter") open?.(row.original);
              }}
            >
              {row.getVisibleCells().map((c) => (
                <td key={c.id}>
                  {flexRender(c.column.columnDef.cell, c.getContext())}
                </td>
              ))}
              {action && (
                <td onClick={(e) => e.stopPropagation()}>
                  {action(row.original)}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Busy() {
  return <LoaderCircle className="animate-spin" size={16} />;
}
export function downloadText(name: string, text: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type: "text/plain" }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 500);
}
