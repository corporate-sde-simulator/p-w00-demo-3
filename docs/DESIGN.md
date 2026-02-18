# ADR-015: Order Processing Pipeline Architecture

**Date:**
**Status:** Accepted
**Authors:** Raj Patel, Nisha Gupta

## Decision

Orders are processed through a sequential 4-stage pipeline:
1. **Inventory Check** — verify and reserve stock
2. **Payment** — charge the customer
3. **Shipping** — generate tracking numbers
4. **Notification** — send confirmation email

## Rationale

Sequential processing ensures each stage completes before the next begins.
If any stage fails, subsequent stages are skipped and the order is marked failed.

## Data Flow

`
Order (pending)
    -> InventoryService.check_and_reserve()
    -> PaymentService.charge()
    -> Assign tracking number
    -> Send notification email
    -> Order (shipped)
`

## Key Invariants

- Inventory must be decremented for ALL items, not just some
- Payment failure must set status to 'failed' (not leave as 'pending')
- Notifications must use the CURRENT order's email, not any cached value
- Health checks must count ALL types of failures, including stuck orders
- High-value orders should not be silently rejected
