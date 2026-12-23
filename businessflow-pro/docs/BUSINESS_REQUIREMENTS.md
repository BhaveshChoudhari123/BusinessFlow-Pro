# Business requirements

| User need | Acceptance example | Evidence |
| --- | --- | --- |
| Avoid overselling | Two concurrent orders compete for the final two units. Only one is accepted | Concurrent order test |
| Protect separate companies | A user cannot read a foreign product or file and cannot switch without membership | Isolation and attachment tests |
| Explain settlement shortfalls | ₹10 lakh expected and ₹9.2 lakh received yield ₹80,000 under review | Example files and investigation scenario |
| Track cash separately | Delivery posts revenue. Payment clears a balance without adding revenue | Margin and collection tests |
| Prevent duplicate work | Repeated request key returns the same order. Replayed payment file is refused | Replay tests |
| Provide actionable follow-up | Assigned members update tasks and finance staff investigate anomalies | Workflow and permission tests |
| Help purchase planning | Show a replenishment suggestion and flag limited history | Forecast tests and model guide |
| Preserve operational continuity | Restart and restore retain records | Test report |

The product is for small operations teams with shared company records and different levels of access. Decisions about write-offs, purchasing, refund authorization and anomaly classification remain with authorized human operators.
