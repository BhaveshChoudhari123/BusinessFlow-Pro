import * as L from "lucide-react";
export const groups: any[] = [
  [
    "Workspace",
    ["dashboard", "Dashboard", L.LayoutDashboard],
    ["customers", "Customers", L.Users],
    ["leads", "Leads", L.Target],
    ["orders", "Orders", L.ShoppingBag],
    ["products", "Inventory", L.Boxes],
    ["movements", "Stock ledger", L.ArrowRightLeft],
    ["suppliers", "Suppliers", L.Truck],
    ["purchases", "Purchases", L.PackagePlus],
    ["employees", "Employees", L.Contact],
    ["departments", "Departments", L.Network],
    ["tasks", "Tasks", L.ListChecks],
  ],
  [
    "Finance",
    ["finance", "Financial overview", L.Landmark],
    ["invoices", "Invoices", L.FileText],
    ["payments", "Payments", L.Wallet],
    ["expenses", "Expenses", L.Receipt],
    ["ledger", "Financial ledger", L.BookOpen],
    ["reconciliation", "Reconciliation", L.GitCompare],
    ["leakage", "Revenue leakage", L.ShieldAlert],
    ["expected", "Expected settlements", L.CalendarClock],
    ["settlements", "Settlements", L.HandCoins],
    ["cases", "Investigations", L.FolderSearch],
  ],
  [
    "Intelligence",
    ["analytics", "Business analytics", L.ChartColumn],
    ["forecast", "Demand forecast", L.ChartSpline],
    ["anomalies", "Anomaly detection", L.ScanSearch],
    ["assistant", "Flow AI", L.Sparkles],
  ],
  [
    "Management",
    ["notifications", "Notifications", L.Bell],
    ["reports", "Reports", L.Files],
    ["imports", "Import center", L.Upload],
    ["integrations", "Integrations", L.Plug],
    ["events", "Webhook events", L.Webhook],
    ["audit", "Audit logs", L.History],
    ["team", "Team management", L.UserCog],
    ["settings", "Company settings", L.Settings],
    ["profile", "My profile", L.CircleUser],
  ],
];
export const pages = groups.flatMap((g) => g.slice(1));
export const title = (k: string) =>
  pages.find((p) => p[0] === k)?.[1] || "Dashboard";
export const can = (role: string, k: string, write = false) => {
  if (role === "Admin") return true;
  const common = "dashboard notifications profile assistant";
  const map = write
    ? {
        Manager:
          "customers tasks orders products suppliers purchases employees departments leads movements",
        Employee: "customers tasks orders",
        Accountant: "invoices payments expenses settlements expected cases",
      }
    : {
        Manager:
          "customers tasks orders products suppliers purchases employees departments leads movements finance invoices expenses ledger analytics forecast reports imports",
        Employee: "customers orders products tasks",
        Accountant:
          "customers orders products suppliers purchases finance invoices payments expenses ledger reconciliation leakage expected settlements cases analytics anomalies reports imports",
      };
  return ((write ? "" : common + " ") + (map[role] || ""))
    .split(" ")
    .includes(k);
};
export const flow = [
  "Draft",
  "Pending",
  "Confirmed",
  "Processing",
  "Packed",
  "Shipped",
  "Delivered",
];
export const methods = [
  "Cash",
  "Cash on Delivery",
  "UPI",
  "Bank Transfer",
  "Credit Card",
  "Debit Card",
  "External Payment Gateway",
];
export const stages = {
  tasks: ["To Do", "In Progress", "Under Review", "Completed", "Overdue"],
  leads: [
    "New",
    "Contacted",
    "Qualified",
    "Proposal Sent",
    "Negotiation",
    "Won",
    "Lost",
  ],
};
export const roles = ["Admin", "Manager", "Accountant", "Employee"];
export const options: any = {
  priority: ["Medium", "Low", "High", "Urgent"],
  role: roles,
  method: methods,
  condition: ["Resellable", "Damaged"],
  recurring: ["None", "Weekly", "Monthly"],
  tax_mode: ["CGST + SGST", "IGST"],
  reason: ["Stock in", "Stock out", "Adjustment", "Damage", "Transfer"],
  scope: [
    "products",
    "orders",
    "invoices",
    "customers",
    "expenses",
    "payments",
  ],
  category: [
    "Rent",
    "Salaries",
    "Electricity",
    "Marketing",
    "Transportation",
    "Internet",
    "Maintenance",
    "Purchase expenses",
    "Software subscriptions",
    "Other expenses",
    "Income taxes",
  ],
};
export const states: any = {
  ...stages,
  orders: flow.slice(0, 2).reverse(),
  customers: ["Active", "Inactive"],
  payments: [
    "Received",
    "Refund",
    "Failed",
    "Other income",
    "Supplier payment",
  ],
  investigate: ["Open", "Investigating", "Resolved", "Reopened"],
  review: [
    "Under investigation",
    "Confirmed issue",
    "False positive",
    "Resolved",
  ],
};
export const forms: any = {
  customers:
    "name email? phone? company? city? state? country? postal? billing? shipping? type? tags? owner? status notes?",
  leads: "name email? phone? amount owner? due? priority status source? notes?",
  tasks: "name owner due priority status description?",
  employees: "name member_id? department? designation? email? phone?",
  departments: "name description?",
  products:
    "name sku category supplier_id? price cost tax stock reorder lead_days? barcode? location? description?",
  movements: "product_id reason qty source? destination? name?",
  suppliers: "name contact? email? phone? address? lead_days? notes?",
  orders: "customer_id name? method status discount shipping tax_mode items",
  purchases: "supplier_id due name? invoice? items",
  payments: "name status order_id? purchase_id? amount method",
  expenses: "name amount category method date recurring description?",
  expected:
    "name gross date commission fees deductions refund invoice? customer? transaction? payment? method",
  settlements:
    "name reference amount date source transaction? invoice? customer? payment? payment_date? commission? fees? deductions? refund? delivery? tax?",
  terms: "commission fees deductions refund",
  receive: "item_id qty",
  return: "item_id qty condition",
  note: "name",
  investigate: "owner priority status recovery? loss note?",
  review: "status",
  invite: "email role",
  company: "company",
  role: "role",
  settings:
    "name email? phone? address? gstin? currency timezone year_start days tolerance",
  profile: "name daily? weekly? alerts?",
  password: "current password",
  deactivate: "current",
  setup: "current",
  otp: "current token code",
  "disable-otp": "current code",
  keys: "name scope",
  allocate: "settlement_id items",
};
export const cols: any = {
  customers: "name company city email phone status",
  products: "name sku category price stock reserved reorder",
  movements: "name product_id reason before change after reserved date",
  tasks: "name owner due priority status",
  leads: "name amount owner due priority status",
  employees: "name email department designation",
  departments: "name description",
  suppliers: "name contact phone email",
  orders: "name customer date amount payment_status status",
  purchases: "name supplier due amount received paid status",
  payments: "name order_id method date amount status",
  invoices: "name order_id due amount balance status",
  expenses: "name category date amount status",
  ledger: "name account date amount",
  expected: "name date gross commission refund amount",
  settlements: "name reference date amount source",
  cases: "name reference owner priority recovered loss status",
  audit: "name entity record_id actor created_at",
  notifications: "name date status",
  keys: "name scope expires status",
  events: "name external_id date status",
  imports: "name source success failed date",
};
export const singular: any = {
  customers: "customer",
  orders: "order",
  movements: "stock movement",
  tasks: "task",
  suppliers: "supplier",
  purchases: "purchase order",
  products: "product",
  expenses: "expense",
  payments: "payment",
  leads: "lead",
  employees: "employee",
  departments: "department",
  expected: "expected settlement",
  settlements: "settlement",
  keys: "API key",
};
