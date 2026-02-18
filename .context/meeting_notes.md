# Incident Bridge — Order Pipeline P0

**Date:** Feb 16, 2026, 3:00 PM
**Attendees:** Nisha (TL), Raj (Senior), Mike (Ops), Sarah (QA), You (Intern)
**Incident Commander:** Nisha Gupta

---

## Timeline

- 2:45 PM — Grafana alert: order pipeline error rate > 30%
- 3:00 PM — Incident bridge opened. Revenue impact confirmed: /hr
- 3:05 PM — Mike: health endpoint reports 100% healthy (contradicts Grafana)
- 3:10 PM — Sarah: test order for  vanished silently
- 3:15 PM — Raj: notification emails going to wrong customers
- 3:20 PM — Raj: inventory not decrementing properly

## Initial Assessment

Multiple interacting bugs. Likely not a single root cause but 4-5 separate issues
that were latent and triggered by increased weekend load.

## Assignment

- Nisha: Overall coordination
- Raj: Available for questions, will review fix
- Mike: Monitoring dashboards
- **You (Intern):** Debug and fix the pipeline code. Start with src/orderPipeline.py

## Notes from Raj

> "Start with the inventory bug — it's probably the most straightforward.
> The notification bug is likely an off-by-one. The payment thing with high amounts
> smells like a silent filter. And the health check is probably not counting
> all failure types."
