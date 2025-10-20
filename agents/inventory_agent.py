"""
Inventory Agent - Validates stock availability and detects conflicts
"""
import json
import os
from typing import Dict, List
from loguru import logger

class InventoryAgent:
    """Agent responsible for inventory validation and conflict detection."""

    def __init__(self):
        """Initialize inventory agent with data source."""
        self.inventory_path = os.getenv('INVENTORY_DB_PATH', './data/inventory.json')
        self.inventory_data = self._load_inventory()
        logger.debug("Inventory Agent initialized")

    def _load_inventory(self) -> Dict:
        """Load inventory data from JSON file."""
        try:
            if os.path.exists(self.inventory_path):
                with open(self.inventory_path, 'r') as f:
                    return json.load(f)
            else:
                logger.warning(f"Inventory file not found: {self.inventory_path}")
                return {}
        except Exception as e:
            logger.error(f"Error loading inventory: {e}")
            return {}

    def check_availability(self, sku: str, quantity: int) -> Dict:
        """
        Check if SKU is available in requested quantity.

        Args:
            sku: Stock Keeping Unit identifier
            quantity: Requested quantity

        Returns:
            Dictionary with availability status, current stock, conflicts
        """
        logger.debug(f"Checking availability for {sku} (qty: {quantity})")

        # Get SKU data
        item_data = self.inventory_data.get(sku, {})

        if not item_data:
            logger.warning(f"SKU {sku} not found in inventory")
            return {
                'sku': sku,
                'available': False,
                'current_stock': 0,
                'requested': quantity,
                'conflicts': False,
                'lead_time_days': None,
                'substitutable': False
            }

        current_stock = item_data.get('stock', 0)
        reserved = item_data.get('reserved', 0)
        available_stock = current_stock - reserved

        is_available = available_stock >= quantity
        has_conflicts = reserved > 0  # Concurrent orders

        return {
            'sku': sku,
            'available': is_available,
            'current_stock': current_stock,
            'available_stock': available_stock,
            'requested': quantity,
            'conflicts': has_conflicts,
            'lead_time_days': item_data.get('lead_time_days'),
            'substitutable': item_data.get('substitutable', True),
            'category': item_data.get('category'),
            'price': item_data.get('price')
        }

    def get_metadata(self, sku: str) -> Dict:
        """Get full metadata for a SKU."""
        return self.inventory_data.get(sku, {})
