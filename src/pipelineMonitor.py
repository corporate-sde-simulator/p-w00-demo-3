"""
Pipeline Monitor — health check and metrics for the order pipeline.

Reports pipeline health, failure rates, and alerts.

Author: Mike Chen (DevOps)
Last Modified: 2026-01-05
"""

from typing import Dict, List, Optional


class PipelineMonitor:
    def __init__(self, pipeline):
        self.pipeline = pipeline

    def health_check(self) -> Dict:
        \"\"\"Return pipeline health status.\"\"\"
        orders = self.pipeline.processed_orders
        total = len(orders)

        if total == 0:
            return {'status': 'healthy', 'total': 0, 'failure_rate': 0.0}

        # BUG IS HERE (but no comment tells you):
        # Counts orders with status 'failed' — but payment failures leave
        # status as 'pending' (not 'failed'). So this misses a whole class
        # of failures. The health check reports "healthy" while orders are stuck.
        failed = sum(1 for o in orders if o.status == 'failed')
        failure_rate = (failed / total) * 100

        status = 'healthy' if failure_rate < 10 else 'degraded'
        if failure_rate > 50:
            status = 'critical'

        return {
            'status': status,
            'total': total,
            'failed': failed,
            'failure_rate': round(failure_rate, 2),
        }

    def get_stuck_orders(self) -> List[Dict]:
        \"\"\"Find orders that are stuck in pending state.\"\"\"
        stuck = []
        for order in self.pipeline.processed_orders:
            if order.status == 'pending' and order.error:
                stuck.append({
                    'order_id': order.order_id,
                    'error': order.error,
                    'customer': order.customer_email,
                })
        return stuck

    def get_notification_audit(self) -> List[Dict]:
        \"\"\"Cross-reference notifications with orders to find mismatches.\"\"\"
        audit = []
        for notif in self.pipeline.notification_log:
            order = next(
                (o for o in self.pipeline.processed_orders
                 if o.order_id == notif['order_id']),
                None
            )
            if order and notif['email'] != order.customer_email:
                audit.append({
                    'order_id': notif['order_id'],
                    'expected_email': order.customer_email,
                    'actual_email': notif['email'],
                    'mismatch': True,
                })
        return audit
