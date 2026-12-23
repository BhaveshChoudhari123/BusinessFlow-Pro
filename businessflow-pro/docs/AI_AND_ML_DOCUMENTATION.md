# Analytics, models and Flow AI

## Forecasting

The forecast reads the active company's stock movements. It collects up to 366 calendar days of shipments less accepted resellable returns, fills missing days with zero and floors each daily observation at zero. This proxy cannot observe lost demand during stockouts. A damaged return does not reverse the shipment in this series.

**Model set v1** compares the final observed value, the trailing 28-day mean and a weekday mean. With at least 35 days and five nonzero observations, reserve the latest quarter of observations up to 28 days. Fit candidates on earlier data only. Select the smallest holdout mean absolute error (MAE) and refit using all history. RMSE is the square root of mean squared residuals. WAPE is total absolute error divided by total observed demand, expressed as a percentage. A zero denominator is shown as unavailable. These are model selection scores on one split. There is no independent accuracy guarantee.

Choose 7, 30 or 90 days. The buy suggestion rounds up forecast units through the horizon plus product lead time, adds the reorder level and subtracts unreserved stock, with a minimum of zero. The reorder date counts back from projected depletion. Default lead time is seven days. The app has no automatic purchasing. Open orders from suppliers, promotions, monthly seasonality and confidence intervals still need modeling. Limited history uses an unscored moving average.

## Anomaly review

Rules v1 flags large discounts, high refund ratios, failed attempts, repeated same-amount receipts on an order, large adjustments, rising category costs and settlement differences. With 30 or more payment records the service also fits Isolation Forest v1 using amount, order frequency, refund indicator and UTC hour. The model uses 80 trees, random seed 42 and contamination 0.025. The 0–99 display score is a review priority, never a fraud probability. Medium starts at 50, High at 75 and Critical at 90. Models run on request. Review decisions are tenant records. There is no automatic retraining from labels.

The seed inserts known duplicate transaction and refund mismatch markers in settlement details.truth. For a valid evaluation, join alert keys to these rows, label additional examples, reserve a later period and measure precision and recall. Unlabelled records are not verified negatives. No fraud-detection accuracy is claimed.

## Flow AI

```mermaid
flowchart TD
 Q[Question] --> R[Resolve role and tenant]
 R --> Intent[Keyword routing]
 Intent --> Gate{Permitted query?}
 Gate -->|No| Stop[Refuse access]
 Gate -->|Yes| Facts[Predefined calculations]
 Facts --> Mode{Provider enabled?}
 Mode -->|No| Show[Display calculated facts]
 Mode -->|Yes| Summary[Limited results for summarization]
 Summary -->|Success| Note[Show separate AI suggestion]
 Summary -->|Failure| Show
 Show --> History[(User and role history)]
 Note --> History
```

Built-in mode uses keyword selection. It supports low stock, product rankings, receivables, expenses, comparisons, delayed suppliers, demand and settlement summaries subject to role. Other finance questions fall back to a period comparison. A question cannot execute SQL, call tools supplied by a model, alter stock or send money. The assistant can store and delete the user's own conversation.

Ollama and an optional HTTPS chat-completions compatible provider can add suggestions. Both use bounded inputs. A provider can still receive names or business values. Obtain approval before enabling it. The provider never receives database credentials. On failure, the API returns calculated facts. No external model calls were validated here.
