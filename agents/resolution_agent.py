"""
Resolution Agent - Final allocation decision with LLM reasoning
"""
import os
from typing import Dict, List
from loguru import logger

try:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logger.warning("LangChain not available, using rule-based resolution")

class ResolutionAgent:
    """Agent responsible for final allocation decisions using LLM reasoning."""

    def __init__(self):
        """Initialize resolution agent with LLM."""
        self.llm = None

        if LANGCHAIN_AVAILABLE:
            try:
                self.llm = ChatOpenAI(
                    model=os.getenv('MODEL_NAME', 'gpt-4'),
                    temperature=float(os.getenv('TEMPERATURE', '0.1')),
                    max_tokens=int(os.getenv('MAX_TOKENS', '2000'))
                )
                logger.debug("Resolution Agent initialized with LLM")
            except Exception as e:
                logger.warning(f"Could not initialize LLM: {e}")

        if not self.llm:
            logger.info("Using rule-based resolution")

    def allocate(self, context: Dict) -> Dict:
        """
        Make final allocation decision based on all agent inputs.

        Args:
            context: Dictionary containing order, inventory, priority, recommendations, policies

        Returns:
            Allocation result with status, allocations, compensation, reasoning
        """
        order = context['order']
        order_id = order.get('order_id', 'UNKNOWN')

        logger.debug(f"[{order_id}] Making allocation decision")

        if self.llm:
            return self._llm_allocation(context)
        else:
            return self._rule_based_allocation(context)

    def _llm_allocation(self, context: Dict) -> Dict:
        """Use LLM reasoning for allocation decision."""
        order = context['order']
        order_id = order.get('order_id')

        # Build prompt with all context
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """You are an expert order allocation system. Given the following context, 
make a fair allocation decision that maximizes customer satisfaction while respecting business rules.

Return your decision in this JSON format:
{{
  "order_id": "...",
  "status": "allocated|partial|waitlist",
  "allocations": {{
    "SKU-001": {{"allocated": 10, "substitution": null}},
    "SKU-002": {{"allocated": 5, "substitution": "SKU-003", "substitution_qty": 5}}
  }},
  "compensation": {{"type": "discount", "value": "10%", "reason": "..."}},
  "reasoning": "Explain your allocation decision..."
}}"""),
            ("user", """Order: {order}
Inventory Status: {inventory}
Customer Priority Score: {priority_score}
Recommendations: {recommendations}
Applicable Policies: {policies}

Make the allocation decision:""")
        ])

        try:
            prompt = prompt_template.format_messages(
                order=str(context['order']),
                inventory=str(context['inventory']),
                priority_score=context['priority_score'],
                recommendations=str(context['recommendations']),
                policies=str(context['policies'])
            )

            response = self.llm.invoke(prompt)

            # Parse LLM response (simplified - production would use structured output)
            import json
            result = json.loads(response.content)
            return result

        except Exception as e:
            logger.error(f"LLM allocation failed: {e}, falling back to rules")
            return self._rule_based_allocation(context)

    def _rule_based_allocation(self, context: Dict) -> Dict:
        """Fallback rule-based allocation when LLM unavailable."""
        order = context['order']
        order_id = order.get('order_id')
        inventory = context['inventory']
        priority_score = context['priority_score']
        recommendations = context['recommendations']

        allocations = {}
        status = "allocated"
        compensation = None

        # Process each item
        for item in order.get('items', []):
            sku = item['sku']
            requested = item['quantity']

            inv_status = inventory.get(sku, {})
            available = inv_status.get('available_stock', 0)

            if available >= requested:
                # Full allocation
                allocations[sku] = {
                    'allocated': requested,
                    'substitution': None
                }
            elif available > 0:
                # Partial allocation
                allocations[sku] = {
                    'allocated': available,
                    'substitution': None
                }
                status = "partial"
                compensation = {
                    'type': 'discount',
                    'value': '10%',
                    'reason': f'Partial fulfillment on {sku}'
                }
            else:
                # Try substitution
                subs = recommendations.get(sku, [])
                if subs:
                    allocations[sku] = {
                        'allocated': 0,
                        'substitution': subs[0],
                        'substitution_qty': requested
                    }
                    status = "partial"
                else:
                    allocations[sku] = {
                        'allocated': 0,
                        'substitution': None
                    }
                    status = "waitlist"

        reasoning = f"Rule-based allocation. Priority score: {priority_score}. "
        if status == "allocated":
            reasoning += "Full allocation completed."
        elif status == "partial":
            reasoning += "Partial allocation with substitutions/compensation."
        else:
            reasoning += "Items added to waitlist due to stock unavailability."

        return {
            'order_id': order_id,
            'status': status,
            'allocations': allocations,
            'compensation': compensation,
            'resolution_reasoning': reasoning
        }
