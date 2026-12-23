# Interview preparation

Use the example company to demonstrate these answers. State which parts you implemented, reviewed and tested yourself.

## Product and architecture

1. **Why choose this project?** A sale can be recorded while the final bank deposit is missing. Linking the records gives finance staff a specific discrepancy to investigate.
2. **Who uses it?** Administrators configure the workspace, managers operate sales and stock, accountants reconcile money and employees handle assigned work.
3. **What distinguishes the project from basic CRUD?** A single sale changes reservations, invoice balances, order history, cost recognition and settlement expectations under explicit business rules.
4. **Why a modular monolith?** A shared database transaction keeps several closely related operations consistent and simplifies local installation.
5. **Why FastAPI?** Typed request parsing, dependency injection and generated OpenAPI documentation support a small service with common authentication boundaries.
6. **Why React Query?** It manages server state, loading, errors and refetching after a mutation. The server remains authoritative.
7. **Why PostgreSQL?** It provides row locks, transactional constraints and fixed-precision monetary storage. SQLite is convenient for single-machine trials.
8. **What does Nginx do?** It serves a shared origin for the SPA and API, applies request limits and forwards health and documentation routes.
9. **How are background jobs handled?** PostgreSQL stores queued mail and exports. The worker claims eligible rows, retries failures and exposes a heartbeat.
10. **What happens if the mail service goes down?** A business request can commit a queued message. Delivery retries separately. A failed delivery needs attention after the retry limit.

## Authentication and isolation

11. **How is a password stored?** Argon2id generates a salted hash. Login verifies the submitted password through the hashing library.
12. **How does a session work?** The browser stores an opaque HttpOnly cookie. The server finds its digest, expiry and active company before resolving the membership.
13. **How does remember me work?** It makes the cookie persistent and multiplies the server-side lifetime. Logout still invalidates the session.
14. **What protects password recovery?** The application stores an expiring token digest, consumes it once and removes existing sessions after reset.
15. **What is the OTP enrollment flow?** Reconfirm the password, enter a generated secret into an authenticator and prove possession with a time-based code. The server encrypts the enrolled secret.
16. **Why check permissions in the API?** A browser can call an endpoint without using a visible button. Server checks protect the underlying records.
17. **How is the active company chosen?** The server accepts a switch only after checking membership. Ordinary operations use the active session company.
18. **How are stale tabs handled?** The frontend sends its current workspace ID with mutations. A differing session workspace causes a conflict instead of writing to the wrong company.
19. **How are cross-site writes limited?** The same-origin client supplies a required custom header. The API checks cross-site metadata and production origins and uses SameSite cookies.
20. **How are API keys limited?** The server stores a digest, one read scope and a 30-day expiry. A key requires an active administrator membership and is revocable.

## Database and transactions

21. **Where is normalization used?** Orders reference customers, lines reference products and payments reference orders. Separate memberships allow one account to belong to multiple companies.
22. **Why duplicate product values on a line?** The line preserves the agreed price, cost, discount and tax even after catalog changes.
23. **What belongs in JSON?** Optional descriptions and metadata fit well. References, money, quantities and indexed business identifiers have dedicated columns.
24. **How do transactions prevent partial orders?** If one line lacks stock, the database transaction rolls back the entire order, holds and invoice changes.
25. **How do concurrent checkouts avoid overselling?** A PostgreSQL lock on the company serializes business writes. The next request reads committed stock before reserving.
26. **Why might that locking strategy need improvement?** Unrelated writes in one busy company wait on the same lock. Ordered per-product locks could improve concurrency after additional testing.
27. **How is duplicate submission handled?** The API remembers a request key, actor, role and payload fingerprint. A matching replay returns the earlier response.
28. **How are list screens kept manageable?** Queries use tenant and date filters, server-side limits, offsets, sorting and debounced search.
29. **What is the purpose of migrations?** Alembic tracks the deployed revision so a database can acquire new structures without a reset.
30. **How do you verify a backup?** Restore into a new database, compare counts and sums, inspect linked files and sample important workflows before any cutover.

## Business logic

31. **What is available stock?** Physical stock minus held units. Fulfillment also requires sufficient unreserved stock in Main.
32. **When does stock actually fall?** Shipment removes the reserved units and the associated hold. A cancellation before shipment releases the hold.
33. **How do partial receipts work?** A purchase line tracks ordered and received units separately. Only accepted receipt quantities increase stock.
34. **How do you prevent a duplicate return?** Each line accumulates returned units. A new quantity cannot exceed its unreturned balance.
35. **Why does a damaged return affect profit differently?** The customer receives credit, but damaged goods do not return to sellable inventory and their cost is not reversed.
36. **How is a refund capped?** Net cash received minus the remaining amount due is the maximum refundable credit.
37. **Why use Decimal?** Binary floating point cannot represent many currency fractions exactly. Decimal arithmetic and controlled rounding preserve invoice totals.
38. **How is a discount distributed?** Each line receives the difference between the rounded cumulative discount through that line and the amount already allocated.
39. **Why separate revenue and collections?** Delivery earns the sale. Receiving money changes cash and receivables. Adding the payment to sales again would overstate revenue.
40. **What is the tax model?** Product rates apply after discounts. The tax report separates local central and state components or interstate tax according to the order's selected mode. Statutory review remains necessary.

## Reconciliation and intelligence

41. **What is expected net settlement?** Eligible gross value less authorized returns, agreed commission, approved fees and other valid deductions.
42. **Why use the payout's net amount directly?** A bank-net figure already reflects deductions. Subtracting them again understates the deposit.
43. **How do multiple deposits match one order?** Unique transaction references can share an order reference. Their bank-net amounts are summed before comparison.
44. **How do you handle a batch covering several orders?** Allocate the entire deposit across unique expected records. The service checks that allocations exactly sum to the payout.
45. **Is an ₹80,000 difference a loss?** It is an amount under review. A timing delay, fee issue or reference error could explain it. Only an explicit investigation outcome records a confirmed loss.
46. **How are uncertain matches handled?** A short list of suggestions uses date and amount tolerances. Human allocation is required before an ambiguous payout is linked.
47. **How do you handle a repeated file?** The application compares the company's file digest. A confirmed replay is refused. Business reference constraints also protect against duplicate payments.
48. **Why Isolation Forest?** It can prioritize unusual feature combinations without a large labeled training set. A reviewer still decides the outcome.
49. **What happens with little training history?** The anomaly service uses business rules. Forecasts return a limited-history estimate without holdout accuracy claims.
50. **Why use a time-based split?** Earlier data train the candidates and later observations measure error. A random split could leak future information.
51. **How are MAE and RMSE different?** MAE averages absolute errors in units. RMSE squares errors first, making it more sensitive to large misses.
52. **When is WAPE unavailable?** If total observed demand in the evaluation period is zero, division by that total has no useful meaning.
53. **How does Flow AI avoid arbitrary database access?** Intent routing calls predefined permission-checked functions. The optional model can summarize the returned facts and cannot issue SQL.
54. **How did you test the project?** API tests cover permissions, monetary examples and rollback. Browser tests cover real user flows. File tests parse reports and the restore exercise compares stored results.
55. **What would you improve first for commercialization?** Harden tenant enforcement, verify provider-specific sandbox behavior, review accounting with a professional and benchmark larger workloads under simultaneous users.
