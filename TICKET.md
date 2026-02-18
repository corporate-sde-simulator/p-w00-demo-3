# PLATFORM-3999: P0 — Order Processing Pipeline Failures (Revenue Impact)

**Status:** In Progress · **Priority:** Critical (P0)
**Sprint:** Sprint 24 (Emergency) · **Story Points:** 8
**Reporter:** VP Engineering (escalated) · **Assignee:** You (Intern)
**Due:** ASAP — $47K/hr revenue impact
**Labels:** `p0`, `orders`, `pipeline`, `production`, `revenue`
**Epic:** PLATFORM-3900 (Order Processing Engine)
**Task Type:** Code Debugging

---

## ⚠️ THIS IS A PRODUCTION INCIDENT

The order processing pipeline started failing 2 hours ago. Revenue impact is estimated
at $47,000 per hour. The CEO has been notified.

## Symptoms (what's going wrong)

1. **Orders marked "shipped" but inventory not decremented** — warehouse is overselling
2. **Payment charges succeeding but order status stuck at "pending"** — customers charged but see no confirmation
3. **Notification emails sent to wrong customers** — order #5001 confirmation sent to order #5000's customer
4. **High-value orders ($500+) silently dropped** — no error, no log, just vanish
5. **Pipeline reports "all healthy" but 30% of orders are failing** — monitoring is blind

## What We Know

- The pipeline processes orders in 4 stages: Inventory → Payment → Shipping → Notification
- Each stage has its own processor in `src/orderPipeline.py`
- The monitoring/health check is in `src/pipelineMonitor.py`
- Nothing was deployed recently — this might be a latent bug triggered by load

## Acceptance Criteria

- [ ] Inventory correctly decrements when orders are processed
- [ ] Payment success updates order status to "confirmed"
- [ ] Notifications go to the correct customer (not off-by-one)
- [ ] High-value orders are processed (not silently dropped)
- [ ] Health check accurately reports failure rate
- [ ] All tests pass

## ⚡ Important

**There are NO `# BUG:` comments in the code.** This is a debugging task.
You must find the bugs by reading the code and matching it to the symptoms above.

---

### 🔥 Slack Thread — #incidents — Feb 16, 2026

**@devops-bot** 3:00 PM:
> "🚨 ALERT: Order pipeline error rate exceeded 30%. Revenue impact: $47K/hr.
> Paging on-call. CEO notified."

**@mike.chen (Ops)** 3:05 PM:
> "I checked the health endpoint — it reports 100% healthy. But Grafana shows
> 30% of orders failing. The health check itself might be broken."

**@sarah.kim (QA)** 3:10 PM:
> "I ran a test order for $600 and it just… disappeared. No error, no log, nothing.
> But a $50 order went through fine (wrong email though)."

**@raj.patel (Senior Dev)** 3:20 PM:
> "Found something weird in the order log. Order #5001's confirmation was sent to
> order #5000's customer email. Off-by-one maybe? Also the inventory for Widget-A
> shows 100 units available but we've shipped 50. It never decremented."

**@nisha.gupta (Tech Lead)** 3:25 PM:
> "@intern I know this is intense but you've been doing great. This is a real
> debugging challenge — no hint comments, just symptoms. Start with the simplest
> symptom and work outward. You've got this."
