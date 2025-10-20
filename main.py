"""
Main CLI entry point for the Order Management System
"""
import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List
from loguru import logger
from order_system import OrderManagementSystem

def load_order(file_path: str) -> Dict:
    """Load order from JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Order file not found: {file_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in order file: {e}")
        sys.exit(1)

def load_batch_orders(file_path: str) -> List[Dict]:
    """Load multiple orders from JSON file."""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
            return data if isinstance(data, list) else data.get('orders', [])
    except Exception as e:
        logger.error(f"Error loading batch orders: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description="Intelligent Order Management AI System"
    )

    parser.add_argument(
        '--order-file',
        type=str,
        help='Path to single order JSON file'
    )

    parser.add_argument(
        '--batch',
        type=str,
        help='Path to batch orders JSON file'
    )

    parser.add_argument(
        '--concurrency',
        type=int,
        default=5,
        help='Max concurrent orders for batch processing'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '--output',
        type=str,
        help='Output file for results (JSON)'
    )

    args = parser.parse_args()

    # Configure logging
    log_level = "DEBUG" if args.verbose else "INFO"
    logger.remove()
    logger.add(sys.stderr, level=log_level)

    # Initialize system
    logger.info("Initializing Order Management System...")
    system = OrderManagementSystem()

    results = []

    try:
        if args.order_file:
            # Single order processing
            logger.info(f"Loading order from {args.order_file}")
            order = load_order(args.order_file)

            logger.info(f"Processing order {order.get('order_id', 'UNKNOWN')}")
            result = system.process_order(order)
            results.append(result)

            # Display result
            print("\n" + "="*60)
            print(f"Order {result['order_id']} - Status: {result['status']}")
            print("="*60)
            print(json.dumps(result, indent=2))

        elif args.batch:
            # Batch processing
            logger.info(f"Loading batch orders from {args.batch}")
            orders = load_batch_orders(args.batch)

            logger.info(f"Processing {len(orders)} orders (concurrency: {args.concurrency})")
            results = system.process_batch(orders, max_workers=args.concurrency)

            # Display summary
            successful = sum(1 for r in results if r['status'] in ['allocated', 'partial'])
            print(f"\nBatch Processing Complete:")
            print(f"  Total Orders: {len(results)}")
            print(f"  Successful: {successful}")
            print(f"  Failed: {len(results) - successful}")

        else:
            parser.print_help()
            sys.exit(1)

        # Save results if output specified
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2)
            logger.info(f"Results saved to {args.output}")

    except Exception as e:
        logger.error(f"Error processing orders: {e}")
        if args.verbose:
            logger.exception("Detailed error:")
        sys.exit(1)

if __name__ == "__main__":
    main()
