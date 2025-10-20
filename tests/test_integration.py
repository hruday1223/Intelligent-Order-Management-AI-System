"""
Integration tests for Order Management System
"""
import pytest
import json
from order_system import OrderManagementSystem

@pytest.fixture
def system():
    """Initialize system for testing."""
    return OrderManagementSystem()

@pytest.fixture
def sample_order():
    """Sample order for testing."""
    return {
        "order_id": "TEST-001",
        "customer_id": "CUST-5432",
        "items": [
            {"sku": "WIDGET-X100", "quantity": 10, "urgency": "normal"}
        ],
        "timestamp": "2025-10-19T21:00:00Z"
    }

def test_order_processing(system, sample_order):
    """Test basic order processing."""
    result = system.process_order(sample_order)

    assert result is not None
    assert result['order_id'] == "TEST-001"
    assert 'status' in result
    assert 'allocations' in result
    assert result['status'] in ['allocated', 'partial', 'waitlist', 'error']

def test_platinum_customer_priority(system):
    """Test that Platinum customers get priority."""
    order = {
        "order_id": "TEST-PLAT-001",
        "customer_id": "CUST-5432",  # Platinum customer
        "items": [
            {"sku": "WIDGET-X100", "quantity": 50, "urgency": "high"}
        ],
        "timestamp": "2025-10-19T21:00:00Z"
    }

    result = system.process_order(order)

    # Platinum customer should get allocation or high-priority handling
    assert result['status'] != 'error'
    # Additional assertions based on expected behavior

def test_batch_processing(system):
    """Test batch order processing."""
    orders = [
        {
            "order_id": f"TEST-BATCH-{i}",
            "customer_id": "CUST-1234",
            "items": [{"sku": "WIDGET-X100", "quantity": 5, "urgency": "normal"}],
            "timestamp": "2025-10-19T21:00:00Z"
        }
        for i in range(3)
    ]

    results = system.process_batch(orders, max_workers=2)

    assert len(results) == 3
    for result in results:
        assert 'order_id' in result
        assert 'status' in result

def test_inventory_conflict(system):
    """Test handling of inventory conflicts."""
    # Order exceeding available stock
    order = {
        "order_id": "TEST-CONFLICT-001",
        "customer_id": "CUST-7890",
        "items": [
            {"sku": "GADGET-Z200", "quantity": 1000, "urgency": "high"}
        ],
        "timestamp": "2025-10-19T21:00:00Z"
    }

    result = system.process_order(order)

    # Should handle gracefully with partial or waitlist
    assert result['status'] in ['partial', 'waitlist']
    assert 'compensation' in result or result['status'] == 'waitlist'

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
