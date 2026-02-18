# PR #890 Review — Order Pipeline v1 (by Raj Patel)

## Reviewer: Nisha Gupta — Dec 20, 2025

---

**Overall:** Approved with minor concerns. Shipping to prod.

### orderPipeline.py

> **Inventory reservation:**
> The two-pass approach (check then decrement) is correct in principle, but make sure
> the decrement loop actually iterates over ALL items. I see a potential issue with
> the loop variable scope.

> **Payment failure handling:**
> I notice you don't set the order status to 'failed' when payment fails. Is that
> intentional? Seems like it should be explicit.

> **Notification:**
> The indexing into processed_orders looks risky. The order hasn't been appended yet
> when _send_notification runs, so len(processed_orders) - 1 points to the
> previous order, not the current one.

### pipelineMonitor.py

> The health check only counts status == 'failed'. What about orders stuck in 'pending'?
> If payment fails but status stays 'pending', the health check won't see it.

---

**Raj Patel** — Dec 22, 2025

> All valid points. I'll fix these in the next sprint. (Never happened!)
