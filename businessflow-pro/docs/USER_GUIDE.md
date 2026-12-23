# Operator guide

## First sale

1. Create a company. In Company settings confirm the timezone and currency before entering prices. Enter your business address and upload a small logo. The financial year start is saved for reference. Dashboard year presets use calendar years.
2. Add a customer in Customers. Use an address on your test mail system if you want to preview invoices.
3. Add a product in Inventory with a unique SKU, selling price 100, cost 40, tax 10, stock 10 and reorder level 2. Opening stock goes into Main.
4. Create an order for two units with a 20 discount and 12 shipping. Check subtotal 200, tax 18 and total 210. Saving reserves two units. An invoice is created immediately.
5. Select the order and move through Confirmed, Processing, Packed, Shipped and Delivered. Open the row again after each confirmation. Shipping reduces physical stock to eight. Delivery posts sales. Cancelling before shipment releases reservations.
6. Open Invoices. Select the invoice to download its PDF, open a printable view, queue a customer email or record a payment with a unique bank reference. A payment of 210 clears the invoice. Revenue excluding sales tax is 192 and profit before other costs is 112.
7. After receiving a physical return, choose Accept returned goods on the delivered order. Choose one resellable unit. Stock becomes nine and the credit is 99. A damaged unit receives credit without going back into stock. Record a Refund payment with a fresh reference for the approved credit. Shipping remains charged.

## Purchasing and operations

- Create a supplier and a purchase order. Submit and approve the PO. Receive only the quantity that arrived. Open the order again for later receipts. Supplier payments cannot exceed received cost less payments already made. Use its invoice reference and attach the source PDF.
- Stock ledger shows on-hand changes and the resulting quantity held. For a transfer, specify source and destination. Orders reserve in Main. Transfer units back to Main before selling stock stored elsewhere. Adjustment sets the desired total stock and changes the chosen bin by the difference.
- Enter a draft expense with a category and date. Attach a receipt and approve it to post it. A recurring approved expense can generate the next draft when the scheduler runs. Each new draft needs approval.
- Create leads and move them by dragging a card or selecting its stage. Use Convert to customer once. Assign tasks to team memberships. An employee profile is separate from login access. Open a task to comment or attach a document.
- Click a row to inspect history. Use Ctrl K to search. Tables use server pagination. Choose Use date range on list screens to apply the top date filter. Dashboard comparisons use the preceding equal-length window. Inventory and payables are current snapshots.
- In Reports choose CSV, Excel or PDF for immediate download. For long exports, use Queue report and Refresh queue. Ready files expire after roughly one day when the scheduler runs. A worker must be active.
- Flow AI answers read-only questions. Check the dates in the answer. The chat uses built-in time ranges independently of the dashboard picker. On a sparse forecast, read the limited-history label before ordering inventory.

![Mobile layout on synthetic data](mobile.png)
