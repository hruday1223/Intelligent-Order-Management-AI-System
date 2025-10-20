"""
Customer Priority Agent - Calculates customer scoring based on tier, LTV, history
"""
import json
import os
from typing import Dict
from loguru import logger

class CustomerPriorityAgent:
    """Agent responsible for customer priority scoring."""

    TIER_SCORES = {
        'Platinum': 90,
        'Gold': 60,
        'Silver': 30,
        'Bronze': 10
    }

    def __init__(self):
        """Initialize priority agent with customer data."""
        self.customer_path = os.getenv('CUSTOMER_DB_PATH', './data/customers.json')
        self.customer_data = self._load_customers()
        logger.debug("Priority Agent initialized")

    def _load_customers(self) -> Dict:
        """Load customer data from JSON file."""
        try:
            if os.path.exists(self.customer_path):
                with open(self.customer_path, 'r') as f:
                    return json.load(f)
            else:
                logger.warning(f"Customer file not found: {self.customer_path}")
                return {}
        except Exception as e:
            logger.error(f"Error loading customers: {e}")
            return {}

    def calculate_score(self, customer_id: str) -> int:
        """
        Calculate priority score (0-100) based on customer attributes.

        Args:
            customer_id: Customer identifier

        Returns:
            Priority score (0-100)
        """
        logger.debug(f"Calculating priority for customer {customer_id}")

        customer = self.customer_data.get(customer_id, {})

        if not customer:
            logger.warning(f"Customer {customer_id} not found, using default score")
            return 10  # Default minimum score

        # Base score from tier
        tier = customer.get('tier', 'Bronze')
        base_score = self.TIER_SCORES.get(tier, 10)

        # LTV bonus (up to 10 points)
        ltv = customer.get('lifetime_value', 0)
        ltv_bonus = min(int(ltv / 1000), 10)

        # Order history bonus (up to 5 points)
        order_count = customer.get('order_count', 0)
        history_bonus = min(int(order_count / 10), 5)

        # Return rate penalty (subtract up to 10 points)
        return_rate = customer.get('return_rate', 0.0)
        return_penalty = int(return_rate * 10)

        # Calculate final score
        final_score = base_score + ltv_bonus + history_bonus - return_penalty
        final_score = max(0, min(100, final_score))  # Clamp to 0-100

        logger.debug(f"Customer {customer_id} priority: {final_score} (tier: {tier})")
        return final_score

    def get_tier(self, customer_id: str) -> str:
        """Get customer tier."""
        customer = self.customer_data.get(customer_id, {})
        return customer.get('tier', 'Bronze')

    def get_customer_data(self, customer_id: str) -> Dict:
        """Get full customer data."""
        return self.customer_data.get(customer_id, {})
