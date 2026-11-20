from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime


class ConcurrencyDemo:
    """
    Demonstrates concurrent FoodExpress operations using worker pools
    and futures.
    """

    @staticmethod
    def _print_timestamp(message):
        print(f"{message}: {datetime.now().isoformat(timespec='seconds')}")

    @staticmethod
    def run_with_timestamps(label, operation, *args, **kwargs):
        print(f"\n--- {label} ---")
        ConcurrencyDemo._print_timestamp("Before")
        result = operation(*args, **kwargs)
        ConcurrencyDemo._print_timestamp("After")
        return result

    # Scenario 1: Parallel rider matching

    @staticmethod
    def _evaluate_rider(rider, distances, max_distance_km):
        distance = distances.get(rider.rider_id)

        if rider.status.upper() != "AVAILABLE":
            return None

        if distance is None or distance > max_distance_km:
            return None

        return rider, distance

    @staticmethod
    def match_rider(riders, distances, max_distance_km=10,
                    max_workers=4):

        available_candidates = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(
                    ConcurrencyDemo._evaluate_rider,
                    rider,
                    distances,
                    max_distance_km
                )
                for rider in riders
            ]

            for future in as_completed(futures):
                result = future.result()

                if result is not None:
                    available_candidates.append(result)

        if not available_candidates:
            return None

        # Choose the closest eligible rider after all futures finish.
        best_match = min(
            available_candidates,
            key=lambda candidate: (
                candidate[1],
                candidate[0].rider_id
            )
        )

        return best_match[0]

    # Scenario 2: Multi-restaurant order fan-out

    @staticmethod
    def submit_sub_orders(sub_orders, submit_order, max_workers=4):
        """
        sub_orders is a dictionary:
        {restaurant_name: order}

        submit_order is a function that accepts one order.
        """

        confirmations = {}

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_restaurant = {
                executor.submit(submit_order, order): restaurant
                for restaurant, order in sub_orders.items()
            }

            for future in as_completed(future_to_restaurant):
                restaurant = future_to_restaurant[future]

                try:
                    result = future.result()

                    confirmations[restaurant] = {
                        "confirmed": True,
                        "result": result
                    }

                except Exception as error:
                    confirmations[restaurant] = {
                        "confirmed": False,
                        "error": str(error)
                    }

        return confirmations

    # Scenario 3: Delivery ETA recalculation

    @staticmethod
    def recalculate_etas(active_orders, estimate_eta, max_workers=4):
        """
        estimate_eta is a function that accepts one order
        and returns its estimated delivery time in minutes.
        """

        eta_results = {}

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_order = {
                executor.submit(estimate_eta, order): order
                for order in active_orders
            }

            for future in as_completed(future_to_order):
                order = future_to_order[future]

                eta_results[order.order_id] = future.result()

        return eta_results

    # Scenario 4: Restaurant dashboard load

    @staticmethod
    def load_dashboard(queue_loader, active_riders_loader,
                       revenue_loader, max_workers=3):
        """
        Each loader is an independent function that retrieves
        one dashboard metric.
        """

        with ThreadPoolExecutor(max_workers=max_workers) as executor:

            queue_future = executor.submit(queue_loader)
            riders_future = executor.submit(active_riders_loader)
            revenue_future = executor.submit(revenue_loader)

            return {
                "queue": queue_future.result(),
                "active_riders": riders_future.result(),
                "todays_revenue": revenue_future.result()
            }