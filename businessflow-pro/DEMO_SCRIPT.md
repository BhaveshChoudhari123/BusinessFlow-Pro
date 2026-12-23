# Demonstration script

## Two-minute business demonstration

Prepare a signed-in synthetic company and a second empty company with the two example files already imported. Use the demo badge or state explicitly that the records are fictional.

| Time | Show | Say |
| --- | --- | --- |
| 0–20 seconds | Dashboard | “A sale, a payment and a bank deposit can all happen on different dates. This workspace helps me trace them separately.” |
| 20–45 seconds | Orders and inventory | “The order holds units first. Dispatch reduces stock. I can inspect the movement history and the original cost.” |
| 45–75 seconds | Switch to the isolated example company and open Revenue leakage | “These three synthetic orders total ten lakh rupees. The net deposits total nine lakh twenty thousand. Eighty thousand needs review. No loss has been confirmed.” |
| 75–100 seconds | DEMO-COD investigation | “I assign this case, add evidence and record only a verified recovery. The original difference remains visible.” |
| 100–120 seconds | Reports or Flow AI | “I can export the comparison or ask for outstanding payments. The result is limited to the active company and my role.” |

## Five-minute technical walkthrough

- **0–1 minute.** Trace a browser request from React Query through FastAPI to a server-side session. Switch companies and show that a customer in the first company disappears from the second.
- **1–2 minutes.** Open the stock movement history. Explain the transaction, company row lock, reservation and dispatch. Show test_simultaneous and test_failed_rollback.
- **2–3 minutes.** Create an order with two items and point out historical prices. Show the invoice and how a payment changes outstanding cash separately from revenue. Explain the refund cap.
- **3–4 minutes.** Upload a settlement file. Map columns, preview, confirm and demonstrate the replay warning. Show a short payment, a manual split and the difference between open risk and confirmed loss.
- **4–5 minutes.** Open a forecast and compare MAE on a time-ordered holdout. Explain sparse history and read-only assistant functions. End with actual test results and the limitations of the deployment configuration.
