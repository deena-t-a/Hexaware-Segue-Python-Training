from collections import defaultdict
from datetime import datetime, timedelta


class ReportGenerator:

    @staticmethod
    def get_top_selling_items(items, top_n):
        sales = defaultdict(int)

        for order in items:
            for order_item in order.items:
                if order_item.menu_item is not None:
                    sales[order_item.menu_item] += order_item.quantity

        return sorted(
            sales.items(),
            key=lambda entry: entry[1],
            reverse=True
        )[:max(0, top_n)]

    @staticmethod
    def get_busiest_restaurants(orders, top_n):
        counts = defaultdict(int)

        for order in orders:
            if order.restaurant is not None:
                counts[order.restaurant] += 1

        return sorted(
            counts.items(),
            key=lambda entry: entry[1],
            reverse=True
        )[:max(0, top_n)]

    @staticmethod
    def get_average_delivery_time_by_restaurant(orders):
        delivery_times = defaultdict(list)

        for order in orders:
            if (
                order.status.lower() == "delivered"
                and order.restaurant is not None
                and order.delivered_at is not None
                and order.order_date is not None
            ):
                duration = (
                    order.delivered_at - order.order_date
                ).total_seconds() / 60

                if duration >= 0:
                    delivery_times[order.restaurant].append(duration)

        return [
            (restaurant, sum(times) / len(times))
            for restaurant, times in delivery_times.items()
        ]

    @staticmethod
    def get_idle_riders(riders, idle_threshold_minutes=30, now=None):
        current_time = now or datetime.now()
        threshold = timedelta(minutes=idle_threshold_minutes)

        return [
            rider for rider in riders
            if (
                rider.status.upper() == "AVAILABLE"
                and rider.available_since is not None
                and current_time - rider.available_since >= threshold
            )
        ]

    @staticmethod
    def get_revenue_by_restaurant(orders):
        revenue = defaultdict(float)

        for order in orders:
            if order.restaurant is not None:
                amount = getattr(order, "total_amount", None)

                if amount is None:
                    amount = order.calculate_total()

                revenue[order.restaurant] += float(amount)

        return sorted(
            revenue.items(),
            key=lambda entry: entry[1],
            reverse=True
        )

    @staticmethod
    def get_frequent_customers(orders, min_orders):
        counts = defaultdict(int)

        for order in orders:
            if order.customer is not None:
                counts[order.customer] += 1

        return [
            (customer, count)
            for customer, count in counts.items()
            if count > min_orders
        ]