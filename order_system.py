"""
Main Order Management System orchestrator
Coordinates all agents to process orders
"""
import os
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
from loguru import logger

from agents.inventory_agent import InventoryAgent
from agents.priority_agent import CustomerPriorityAgent
from agents.recommendation_agent import RecommendationAgent
from agents.policy_agent import PolicyAgent
from agents.resolution_agent import ResolutionAgent

load_dotenv()

class OrderManagementSystem:
    """Main system orchestrating all agents for order processing."""

    def __init__(self):
        """Initialize all agents."""
        logger.info("Initializing Order Management System agents...")

        self.inventory_agent = InventoryAgent()
        self.priority_agent = CustomerPriorityAgent()
        self.recommendation_agent = RecommendationAgent()
        self.policy_agent = PolicyAgent()
        self.resolution_agent = ResolutionAgent()

        logger.info("All agents initialized successfully")

    def process_order(self, order: Dict) -> Dict:
        """
        Process a single order through the agent pipeline.

        Args:
            order: Order dictionary with order_id, customer_id, items, etc.

        Returns:
            Allocation result with status, allocations, compensation, reasoning
        """
        order_id = order.get('order_id', 'UNKNOWN')
        customer_id = order.get('customer_id')
        items = order.get('items', [])

        logger.info(f"Processing order {order_id} for customer {customer_id}")

        try:
            # Step 1: Check inventory availability
            logger.debug(f"[{order_id}] Step 1: Checking inventory")
            inventory_status = {}
            for item in items:
                sku = item['sku']
                quantity = item['quantity']
                availability = self.inventory_agent.check_availability(sku, quantity)
                inventory_status[sku] = availability

            # Step 2: Calculate customer priority
            logger.debug(f"[{order_id}] Step 2: Calculating customer priority")
            priority_score = self.priority_agent.calculate_score(customer_id)

            # Step 3: Get substitution recommendations for unavailable items
            logger.debug(f"[{order_id}] Step 3: Finding substitutions")
            recommendations = {}
            for sku, status in inventory_status.items():
                if not status['available'] or status['conflicts']:
                    substitutes = self.recommendation_agent.suggest_substitutions(sku)
                    recommendations[sku] = substitutes

            # Step 4: Retrieve relevant policies
            logger.debug(f"[{order_id}] Step 4: Retrieving policies")
            context = f"Customer tier: {self.priority_agent.get_tier(customer_id)}, Priority: {priority_score}"
            policies = self.policy_agent.retrieve_policies(context)

            # Step 5: Final allocation decision
            logger.debug(f"[{order_id}] Step 5: Making allocation decision")
            allocation_context = {
                'order': order,
                'inventory': inventory_status,
                'priority_score': priority_score,
                'recommendations': recommendations,
                'policies': policies
            }

            result = self.resolution_agent.allocate(allocation_context)

            logger.info(f"[{order_id}] Processing complete - Status: {result['status']}")
            return result

        except Exception as e:
            logger.error(f"[{order_id}] Error processing order: {e}")
            return {
                'order_id': order_id,
                'status': 'error',
                'error': str(e),
                'allocations': {},
                'reasoning': f"System error: {str(e)}"
            }

    def process_batch(self, orders: List[Dict], max_workers: int = 5) -> List[Dict]:
        """
        Process multiple orders concurrently.

        Args:
            orders: List of order dictionaries
            max_workers: Maximum concurrent workers

        Returns:
            List of allocation results
        """
        logger.info(f"Starting batch processing of {len(orders)} orders")
        results = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_order = {
                executor.submit(self.process_order, order): order 
                for order in orders
            }

            for future in as_completed(future_to_order):
                order = future_to_order[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Order {order.get('order_id')} failed: {e}")
                    results.append({
                        'order_id': order.get('order_id', 'UNKNOWN'),
                        'status': 'error',
                        'error': str(e)
                    })

        logger.info(f"Batch processing complete: {len(results)} orders processed")
        return results
