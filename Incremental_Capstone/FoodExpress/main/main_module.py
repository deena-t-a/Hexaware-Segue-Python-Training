
from datetime import datetime
from decimal import Decimal, InvalidOperation

from dao.customer_service_impl import CustomerServiceImpl
from dao.restaurant_service_impl import RestaurantServiceImpl
from dao.menu_item_service_impl import MenuItemServiceImpl
from dao.rider_service_impl import RiderServiceImpl
from dao.order_service_impl import OrderServiceImpl
from dao.order_item_service_impl import OrderItemServiceImpl
from dao.report_generator import ReportGenerator
from dao.concurrency_demo import ConcurrencyDemo

from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.rider import Rider
from entity.order import Order
from entity.order_item import OrderItem

from util.db_connection import DBConnection


# ---------- Input helpers ----------

def read_int(message, minimum=None):
    while True:
        try:
            value = int(input(message))
            if minimum is not None and value < minimum:
                print(f"Enter a value greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")


def read_float(message, minimum=None):
    while True:
        try:
            value = float(input(message))
            if minimum is not None and value < minimum:
                print(f"Enter a value greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def read_text(message):
    while True:
        value = input(message).strip()
        if value:
            return value
        print("This field cannot be blank.")


def pause():
    input("\nPress Enter to continue...")


def display_records(records):
    if not records:
        print("No records found.")
        return

    for record in records:
        print(record)


def get_by_id(service, method_name, record_id):
    return getattr(service, method_name)(record_id)


# ---------- Entity creation helpers ----------

def create_customer():
    return Customer(
        customer_id=0,
        first_name=read_text("First name: "),
        last_name=read_text("Last name: "),
        phone=read_text("Phone: "),
        address=read_text("Address: ")
    )


def create_restaurant():
    return Restaurant(
        restaurant_id=0,
        name=read_text("Restaurant name: "),
        cuisine=read_text("Cuisine: "),
        city=read_text("City: "),
        capacity_per_hour=read_int("Capacity per hour: ", 1)
    )


def create_menu_item(restaurant_service):
    display_records(restaurant_service.get_all_restaurants())
    restaurant_id = read_int("Restaurant ID for this item: ", 1)

    restaurant_service.get_restaurant_by_id(restaurant_id)

    return MenuItem(
        item_id=0,
        item_name=read_text("Item name: "),
        price=read_float("Price: ", 0),
        restaurant_id=restaurant_id
    )


def create_rider():
    return Rider(
        rider_id=0,
        first_name=read_text("First name: "),
        last_name=read_text("Last name: "),
        phone=read_text("Phone: "),
        vehicle_type=read_text("Vehicle type: "),
        status="Available"
    )


def create_order(customer_service, restaurant_service,
                 menu_item_service):
    print("\nAvailable customers:")
    display_records(customer_service.get_all_customers())
    customer_id = read_int("Customer ID: ", 1)
    customer = customer_service.get_customer_by_id(customer_id)

    print("\nAvailable restaurants:")
    display_records(restaurant_service.get_all_restaurants())
    restaurant_id = read_int("Restaurant ID: ", 1)
    restaurant = restaurant_service.get_restaurant_by_id(restaurant_id)

    order = Order(
        order_id=0,
        customer=customer,
        restaurant=restaurant
    )

    print("\nAvailable menu items:")
    display_records(menu_item_service.get_all_menu_items())

    while True:
        item_id = read_int("Menu item ID (0 to finish): ", 0)
        if item_id == 0:
            break

        menu_item = menu_item_service.get_menu_item_by_id(item_id)

        if menu_item.restaurant_id != restaurant_id:
            print("That menu item does not belong to the selected restaurant.")
            continue

        quantity = read_int("Quantity: ", 1)
        order.add_item(OrderItem(menu_item=menu_item, quantity=quantity))

    if not order.items:
        print("An order must contain at least one item.")
        return None

    print(f"Order total: {order.calculate_total()}")
    return order


def create_order_item(order_service, menu_item_service):
    print("\nAvailable orders:")
    display_records(order_service.get_all_orders())
    order_id = read_int("Order ID: ", 1)
    order_service.get_order_by_id(order_id)

    print("\nAvailable menu items:")
    display_records(menu_item_service.get_all_menu_items())
    item_id = read_int("Menu item ID: ", 1)
    menu_item = menu_item_service.get_menu_item_by_id(item_id)

    quantity = read_int("Quantity: ", 1)

    return OrderItem(
        order_item_id=0,
        menu_item=menu_item,
        quantity=quantity,
        order_id=order_id
    )


# ---------- Generic CRUD menu ----------

def crud_menu(title, service, id_label, get_all_method,
              get_one_method, add_method, update_method,
              delete_method, create_function,
              update_function=None):

    while True:
        print(f"\n--- {title} ---")
        print("1. Get by ID")
        print("2. Get all")
        print("3. Add")
        print("4. Update")
        print("5. Delete")
        print("0. Back")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                record_id = read_int(f"{id_label}: ", 1)
                record = get_by_id(service, get_one_method, record_id)
                print(record)

            elif choice == "2":
                display_records(getattr(service, get_all_method)())

            elif choice == "3":
                record = create_function()
                if record is not None:
                    result = getattr(service, add_method)(record)
                    print("Record added successfully.")
                    if result is not None:
                        print(result)

            elif choice == "4":
                record_id = read_int(f"{id_label}: ", 1)
                record = get_by_id(service, get_one_method, record_id)

                if update_function:
                    update_function(record)

                getattr(service, update_method)(record)
                print("Record updated successfully.")

            elif choice == "5":
                record_id = read_int(f"{id_label}: ", 1)
                getattr(service, delete_method)(record_id)
                print("Record deleted successfully.")

            elif choice == "0":
                break

            else:
                print("Invalid option. Please choose from the menu.")

        except Exception as error:
            print(f"Operation failed: {error}")

        pause()


# ---------- Update helpers ----------

def update_customer(customer):
    customer.first_name = read_text("New first name: ")
    customer.last_name = read_text("New last name: ")
    customer.phone = read_text("New phone: ")
    customer.address = read_text("New address: ")


def update_restaurant(restaurant):
    restaurant.name = read_text("New restaurant name: ")
    restaurant.cuisine = read_text("New cuisine: ")
    restaurant.city = read_text("New city: ")
    restaurant.capacity_per_hour = read_int("New capacity per hour: ", 1)


def update_menu_item(item):
    item.item_name = read_text("New item name: ")
    item.price = read_float("New price: ", 0)


def update_rider(rider):
    rider.first_name = read_text("New first name: ")
    rider.last_name = read_text("New last name: ")
    rider.phone = read_text("New phone: ")
    rider.vehicle_type = read_text("New vehicle type: ")
    rider.status = read_text("New status (Available/Busy/Offline): ")


def update_order(order):
    print(f"Current status: {order.status}")
    order.status = read_text("New order status: ")


def update_order_item(order_item):
    order_item.quantity = read_int("New quantity: ", 1)


# ---------- Domain operations ----------

def domain_operations(customer_service, restaurant_service,
                      menu_item_service, rider_service,
                      order_service, order_item_service):

    while True:
        print("\n--- Domain Operations ---")
        print("1. Get customer's full name")
        print("2. Customer places an order")
        print("3. Check restaurant capacity")
        print("4. Restaurant accepts an order")
        print("5. Update menu item price")
        print("6. Rider accepts an order")
        print("7. Rider completes delivery")
        print("8. Calculate order total")
        print("9. Assign rider to an order")
        print("10. Mark order as delivered")
        print("11. Calculate order-item subtotal")
        print("0. Back")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                customer_id = read_int("Customer ID: ", 1)
                customer = customer_service.get_customer_by_id(customer_id)
                print("Full name:", customer.get_full_name())

            elif choice == "2":
                customer_id = read_int("Customer ID: ", 1)
                customer = customer_service.get_customer_by_id(customer_id)
                order_id = read_int("Order ID: ", 1)
                order = order_service.get_order_by_id(order_id)
                customer.place_order(order)
                print("Customer order operation completed.")

            elif choice == "3":
                restaurant_id = read_int("Restaurant ID: ", 1)
                restaurant = restaurant_service.get_restaurant_by_id(
                    restaurant_id
                )
                print("At capacity:", restaurant.is_at_capacity())

            elif choice == "4":
                order_id = read_int("Order ID: ", 1)
                order = order_service.get_order_by_id(order_id)
                restaurant = order.restaurant
                restaurant.accept_order(order)
                print("Restaurant accepted the order.")

            elif choice == "5":
                item_id = read_int("Menu item ID: ", 1)
                item = menu_item_service.get_menu_item_by_id(item_id)
                new_price = read_float("New price: ", 0)
                item.update_price(new_price)
                menu_item_service.update_menu_item(item)
                print("Menu item price updated.")

            elif choice == "6":
                order_id = read_int("Order ID: ", 1)
                order = order_service.get_order_by_id(order_id)
                rider_id = read_int("Rider ID: ", 1)
                rider = rider_service.get_rider_by_id(rider_id)
                order.assign_rider(rider)
                order_service.update_order(order)
                rider_service.update_rider(rider)
                print("Rider assigned successfully.")

            elif choice == "7":
                rider_id = read_int("Rider ID: ", 1)
                rider = rider_service.get_rider_by_id(rider_id)

                # Save the order before complete_delivery clears current_order.
                delivery_order = rider.current_order

                if delivery_order is None:
                    print("This rider does not have an active delivery.")
                else:
                    rider.complete_delivery()
                    order_service.update_order(delivery_order)
                    rider_service.update_rider(rider)
                    print("Delivery completed.")

            elif choice == "8":
                order_id = read_int("Order ID: ", 1)
                order = order_service.get_order_by_id(order_id)
                print("Order total:", order.calculate_total())

            elif choice == "9":
                order_id = read_int("Order ID: ", 1)
                order = order_service.get_order_by_id(order_id)
                rider_id = read_int("Rider ID: ", 1)
                rider = rider_service.get_rider_by_id(rider_id)
                order.assign_rider(rider)
                order_service.update_order(order)
                rider_service.update_rider(rider)
                print("Rider assigned successfully.")

            elif choice == "10":
                order_id = read_int("Order ID: ", 1)
                order = order_service.get_order_by_id(order_id)
                order.mark_delivered()
                order_service.update_order(order)
                print("Order marked as delivered.")

            elif choice == "11":
                item_id = read_int("Order item ID: ", 1)
                item = order_item_service.get_order_item_by_id(item_id)
                print("Subtotal:", item.subtotal())

            elif choice == "0":
                break

            else:
                print("Invalid option.")

        except Exception as error:
            print(f"Domain operation failed: {error}")

        pause()


# ---------- Reports ----------

def report_menu(customer_service, restaurant_service,
                menu_item_service, rider_service,
                order_service, order_item_service):

    while True:
        print("\n--- Reports ---")
        print("1. Top-selling items")
        print("2. Busiest restaurants")
        print("3. Average delivery time by restaurant")
        print("4. Idle riders")
        print("5. Revenue by restaurant")
        print("6. Frequent customers")
        print("0. Back")

        choice = input("Choose a report: ").strip()

        try:
            orders = order_service.get_all_orders()

            if choice == "1":
                top_n = read_int("Number of top items: ", 1)
                items = order_item_service.get_all_order_items()
                result = ReportGenerator.get_top_selling_items(items, top_n)

            elif choice == "2":
                top_n = read_int("Number of restaurants: ", 1)
                result = ReportGenerator.get_busiest_restaurants(
                    orders, top_n
                )

            elif choice == "3":
                result = ReportGenerator.get_average_delivery_time_by_restaurant(
                    orders
                )

            elif choice == "4":
                riders = rider_service.get_all_riders()
                threshold = read_int("Idle threshold in minutes: ", 0)
                result = ReportGenerator.get_idle_riders(
                    riders, threshold, datetime.now()
                )

            elif choice == "5":
                result = ReportGenerator.get_revenue_by_restaurant(orders)

            elif choice == "6":
                minimum = read_int("Minimum number of orders: ", 1)
                result = ReportGenerator.get_frequent_customers(
                    orders, minimum
                )

            elif choice == "0":
                break

            else:
                print("Invalid option.")
                continue

            print("\nReport result:")
            print(result)

        except Exception as error:
            print(f"Unable to generate report: {error}")

        pause()


# ---------- Concurrency demonstrations ----------

def concurrency_menu(customer_service, restaurant_service,
                     rider_service, order_service):

    while True:
        print("\n--- Concurrency Demonstrations ---")
        print("1. Parallel rider matching")
        print("2. Multi-restaurant order fan-out")
        print("3. Delivery ETA recalculation")
        print("4. Dashboard loading")
        print("0. Back")

        choice = input("Choose a scenario: ").strip()

        try:
            riders = rider_service.get_all_riders()
            orders = order_service.get_all_orders()

            if choice == "1":
                available_riders = [
                    rider for rider in riders
                    if rider.status.upper() == "AVAILABLE"
                ]

                distances = {}
                for rider in available_riders:
                    distances[rider.rider_id] = read_float(
                        f"Distance to rider {rider.rider_id} (km): ", 0
                    )

                ConcurrencyDemo.run_with_timestamps(
                    "Parallel rider matching",
                    ConcurrencyDemo.match_rider,
                    available_riders,
                    distances
                )

            elif choice == "2":
                # Demonstrates concurrent dispatch without creating
                # duplicate database orders.
                sample_orders = orders[:4]

                def submit_order(order):
                    return f"Order {order.order_id} dispatched"

                ConcurrencyDemo.run_with_timestamps(
                    "Multi-order fan-out",
                    ConcurrencyDemo.submit_sub_orders,
                    sample_orders,
                    submit_order
                )

            elif choice == "3":
                active_orders = [
                    order for order in orders
                    if order.status.lower() not in ("delivered", "cancelled")
                ]

                def estimate_eta(order):
                    return {
                        "order_id": order.order_id,
                        "estimated_minutes": 30
                    }

                ConcurrencyDemo.run_with_timestamps(
                    "Delivery ETA recalculation",
                    ConcurrencyDemo.recalculate_etas,
                    active_orders,
                    estimate_eta
                )

            elif choice == "4":
                def load_queue():
                    return len([
                        order for order in order_service.get_all_orders()
                        if order.status.lower() not in ("delivered", "cancelled")
                    ])

                def load_active_riders():
                    return len([
                        rider for rider in rider_service.get_all_riders()
                        if rider.status.upper() == "AVAILABLE"
                    ])

                def load_revenue():
                    current_orders = order_service.get_all_orders()
                    return ReportGenerator.get_revenue_by_restaurant(
                        current_orders
                    )

                ConcurrencyDemo.run_with_timestamps(
                    "Dashboard loading",
                    ConcurrencyDemo.load_dashboard,
                    load_queue,
                    load_active_riders,
                    load_revenue
                )

            elif choice == "0":
                break

            else:
                print("Invalid option.")

        except Exception as error:
            print(f"Concurrency demonstration failed: {error}")

        pause()


# ---------- Main application ----------

def main():
    try:
        # Verify the database connection before starting the application.
        DBConnection.get_connection()

        customer_service = CustomerServiceImpl()
        restaurant_service = RestaurantServiceImpl()
        menu_item_service = MenuItemServiceImpl()
        rider_service = RiderServiceImpl()
        order_service = OrderServiceImpl()
        order_item_service = OrderItemServiceImpl()

        while True:
            print("\n========== FOOD EXPRESS ==========")
            print("1. Customer operations")
            print("2. Restaurant operations")
            print("3. Menu Item operations")
            print("4. Rider operations")
            print("5. Order operations")
            print("6. Order Item operations")
            print("7. Domain operations")
            print("8. Reports")
            print("9. Concurrency demonstrations")
            print("0. Exit")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                crud_menu(
                    "Customer Operations", customer_service,
                    "Customer ID", "get_all_customers",
                    "get_customer_by_id", "add_customer",
                    "update_customer", "delete_customer",
                    create_customer, update_customer
                )

            elif choice == "2":
                crud_menu(
                    "Restaurant Operations", restaurant_service,
                    "Restaurant ID", "get_all_restaurants",
                    "get_restaurant_by_id", "add_restaurant",
                    "update_restaurant", "delete_restaurant",
                    create_restaurant, update_restaurant
                )

            elif choice == "3":
                crud_menu(
                    "Menu Item Operations", menu_item_service,
                    "Menu Item ID", "get_all_menu_items",
                    "get_menu_item_by_id", "add_menu_item",
                    "update_menu_item", "delete_menu_item",
                    lambda: create_menu_item(restaurant_service),
                    update_menu_item
                )

            elif choice == "4":
                crud_menu(
                    "Rider Operations", rider_service,
                    "Rider ID", "get_all_riders",
                    "get_rider_by_id", "add_rider",
                    "update_rider", "delete_rider",
                    create_rider, update_rider
                )

            elif choice == "5":
                crud_menu(
                    "Order Operations", order_service,
                    "Order ID", "get_all_orders",
                    "get_order_by_id", "add_order",
                    "update_order", "delete_order",
                    lambda: create_order(
                        customer_service,
                        restaurant_service,
                        menu_item_service
                    ),
                    update_order
                )

            elif choice == "6":
                crud_menu(
                    "Order Item Operations", order_item_service,
                    "Order Item ID", "get_all_order_items",
                    "get_order_item_by_id", "add_order_item",
                    "update_order_item", "delete_order_item",
                    lambda: create_order_item(
                        order_service, menu_item_service
                    ),
                    update_order_item
                )

            elif choice == "7":
                domain_operations(
                    customer_service, restaurant_service,
                    menu_item_service, rider_service,
                    order_service, order_item_service
                )

            elif choice == "8":
                report_menu(
                    customer_service, restaurant_service,
                    menu_item_service, rider_service,
                    order_service, order_item_service
                )

            elif choice == "9":
                concurrency_menu(
                    customer_service, restaurant_service,
                    rider_service, order_service
                )

            elif choice == "0":
                print("Thank you for using FoodExpress!")
                break

            else:
                print("Invalid choice. Please select from 0 to 9.")

    except Exception as error:
        print(f"Unable to start FoodExpress: {error}")

    finally:
        DBConnection.close_connection()
        print("Database connection closed.")


if __name__ == "__main__":
    main()
