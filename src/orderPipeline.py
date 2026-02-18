"""
Order Processing Pipeline — processes customer orders through 4 stages.

Stages: Inventory Check -> Payment -> Shipping -> Notification
Each stage must succeed before the next runs.

Author: Raj Patel (Senior Dev)
Last Modified: 2025-12-20
"""

from typing import Any, Dict, List, Optional
from datetime import datetime


class Order:
    def __init__(self, order_id: int, customer_email: str, items: List[Dict],
                 total_amount: float):
        self.order_id = order_id
        self.customer_email = customer_email
        self.items = items  # [{'sku': 'WIDGET-A', 'qty': 2}, ...]
        self.total_amount = total_amount
        self.status = 'pending'
        self.payment_id: Optional[str] = None
        self.tracking_number: Optional[str] = None
        self.error: Optional[str] = None


class InventoryService:
    def __init__(self):
        self.stock: Dict[str, int] = {}

    def set_stock(self, sku: str, quantity: int):
        self.stock[sku] = quantity

    def check_and_reserve(self, items: List[Dict]) -> bool:
        \"\"\"Check if all items are in stock. If yes, decrement inventory.\"\"\"
        # First pass: check availability
        for item in items:
            sku = item['sku']
            qty = item['qty']
            available = self.stock.get(sku, 0)
            if available < qty:
                return False

        # Second pass: decrement stock
        # BUG IS HERE (but no comment tells you):
        # This loop uses 'item' but doesn't iterate — it only processes
        # the LAST item from the check loop above (Python loop variable leak).
        # All items appear reserved but only the last one's stock is decremented.
        self.stock[item['sku']] -= item['qty']

        return True

    def get_stock(self, sku: str) -> int:
        return self.stock.get(sku, 0)


class PaymentService:
    def __init__(self):
        self.transactions: List[Dict] = []
        self.max_amount = 500.0

    def charge(self, order_id: int, amount: float, email: str) -> Optional[str]:
        \"\"\"Charge the customer. Returns transaction ID or None if failed.\"\"\"
        # Fraud protection: reject suspiciously high amounts
        # BUG IS HERE (but no comment tells you):
        # This silently returns None for orders over $500 — no error raised,
        # no log entry. The caller doesn't distinguish between "payment failed"
        # and "order too expensive". High-value orders just vanish.
        if amount > self.max_amount:
            return None

        txn_id = f\"TXN-{order_id}-{len(self.transactions) + 1}\"
        self.transactions.append({
            'txn_id': txn_id,
            'order_id': order_id,
            'amount': amount,
            'email': email,
            'timestamp': datetime.now().isoformat(),
        })
        return txn_id


class OrderPipeline:
    def __init__(self):
        self.inventory = InventoryService()
        self.payment = PaymentService()
        self.processed_orders: List[Order] = []
        self.notification_log: List[Dict] = []

    def process_order(self, order: Order) -> bool:
        \"\"\"Process an order through all 4 stages.\"\"\"
        # Stage 1: Inventory
        if not self.inventory.check_and_reserve(order.items):
            order.status = 'failed'
            order.error = 'Insufficient inventory'
            self.processed_orders.append(order)
            return False

        # Stage 2: Payment
        txn_id = self.payment.charge(order.order_id, order.total_amount,
                                      order.customer_email)
        if txn_id is None:
            order.error = 'Payment failed'
            # BUG IS HERE (but no comment tells you):
            # Order status is never set to 'failed' here — it stays 'pending'.
            # The error message is set but status is not updated.
            # So the order appears as 'pending' forever even though payment failed.
            self.processed_orders.append(order)
            return False

        order.payment_id = txn_id

        # Stage 3: Shipping
        order.tracking_number = f\"SHIP-{order.order_id}\"
        order.status = 'shipped'

        # Stage 4: Notification
        self._send_notification(order)

        self.processed_orders.append(order)
        return True

    def _send_notification(self, order: Order):
        \"\"\"Send order confirmation email.\"\"\"
        # BUG IS HERE (but no comment tells you):
        # Uses len(self.processed_orders) as the index to find the customer,
        # but the current order hasn't been appended yet. So this grabs the
        # PREVIOUS order's email (off-by-one). When processed_orders is empty,
        # it falls back to order.customer_email (correct for the first order only).
        if self.processed_orders:
            idx = len(self.processed_orders) - 1
            target_email = self.processed_orders[idx].customer_email
        else:
            target_email = order.customer_email

        self.notification_log.append({
            'order_id': order.order_id,
            'email': target_email,
            'type': 'order_confirmation',
            'timestamp': datetime.now().isoformat(),
        })

    def get_results(self) -> List[Dict]:
        return [{
            'order_id': o.order_id,
            'status': o.status,
            'payment_id': o.payment_id,
            'tracking': o.tracking_number,
            'error': o.error,
        } for o in self.processed_orders]
