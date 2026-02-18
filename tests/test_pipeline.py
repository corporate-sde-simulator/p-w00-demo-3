"""
Tests for Order Processing Pipeline.
Run with: python -m pytest tests/ -v

These tests document what SHOULD happen. Use them to find the bugs.
"""

import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from orderPipeline import Order, OrderPipeline, InventoryService, PaymentService
from pipelineMonitor import PipelineMonitor


class TestInventory:
    def test_single_item_reservation(self):
        inv = InventoryService()
        inv.set_stock('WIDGET-A', 100)
        result = inv.check_and_reserve([{'sku': 'WIDGET-A', 'qty': 5}])
        assert result is True
        assert inv.get_stock('WIDGET-A') == 95  # Should decrement

    def test_multi_item_reservation(self):
        """ALL items should be decremented, not just the last one."""
        inv = InventoryService()
        inv.set_stock('WIDGET-A', 100)
        inv.set_stock('WIDGET-B', 50)

        result = inv.check_and_reserve([
            {'sku': 'WIDGET-A', 'qty': 10},
            {'sku': 'WIDGET-B', 'qty': 5},
        ])
        assert result is True
        assert inv.get_stock('WIDGET-A') == 90, "Widget-A should be decremented too"
        assert inv.get_stock('WIDGET-B') == 45

    def test_insufficient_stock(self):
        inv = InventoryService()
        inv.set_stock('WIDGET-A', 2)
        result = inv.check_and_reserve([{'sku': 'WIDGET-A', 'qty': 5}])
        assert result is False


class TestPayment:
    def test_normal_charge(self):
        pay = PaymentService()
        txn = pay.charge(1001, 49.99, 'user@test.com')
        assert txn is not None

    def test_high_value_order(self):
        """Orders over  should NOT be silently dropped."""
        pay = PaymentService()
        txn = pay.charge(1001, 750.00, 'user@test.com')
        assert txn is not None, "High-value orders should be processed, not dropped"


class TestPipeline:
    def _make_pipeline(self):
        pipeline = OrderPipeline()
        pipeline.inventory.set_stock('WIDGET-A', 100)
        pipeline.inventory.set_stock('WIDGET-B', 50)
        return pipeline

    def test_simple_order(self):
        pipeline = self._make_pipeline()
        order = Order(5001, 'alice@test.com',
                      [{'sku': 'WIDGET-A', 'qty': 2}], 49.99)
        result = pipeline.process_order(order)
        assert result is True
        assert order.status == 'shipped'

    def test_payment_failure_sets_status(self):
        """Payment failure should set status to 'failed', not leave as 'pending'."""
        pipeline = self._make_pipeline()
        order = Order(5001, 'alice@test.com',
                      [{'sku': 'WIDGET-A', 'qty': 1}], 999.99)
        result = pipeline.process_order(order)
        assert order.status == 'failed', "Status should be 'failed', not 'pending'"

    def test_notification_correct_email(self):
        """Each order's notification should go to THAT order's customer."""
        pipeline = self._make_pipeline()

        order1 = Order(5000, 'alice@test.com',
                       [{'sku': 'WIDGET-A', 'qty': 1}], 25.00)
        order2 = Order(5001, 'bob@test.com',
                       [{'sku': 'WIDGET-B', 'qty': 1}], 30.00)

        pipeline.process_order(order1)
        pipeline.process_order(order2)

        notif = pipeline.notification_log[-1]
        assert notif['order_id'] == 5001
        assert notif['email'] == 'bob@test.com', \
            f"Order 5001's email should be bob@test.com, got {notif['email']}"


class TestMonitor:
    def test_health_counts_all_failures(self):
        """Health check should count ALL failures, including stuck 'pending' orders."""
        pipeline = OrderPipeline()
        pipeline.inventory.set_stock('WIDGET-A', 100)

        # Process a normal order (success)
        pipeline.process_order(Order(1, 'a@test.com',
                                     [{'sku': 'WIDGET-A', 'qty': 1}], 25.00))
        # Process a high-value order (will fail silently)
        pipeline.process_order(Order(2, 'b@test.com',
                                     [{'sku': 'WIDGET-A', 'qty': 1}], 999.99))

        monitor = PipelineMonitor(pipeline)
        health = monitor.health_check()

        # 1 of 2 orders failed — should NOT report 0% failure rate
        assert health['failed'] >= 1, \
            f"Expected at least 1 failure, got {health['failed']}"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
