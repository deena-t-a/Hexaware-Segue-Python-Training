from entity.rider import Rider
from dao.concurrency_demo import ConcurrencyDemo


def main():
    riders = [
        Rider(1, "Arun", "Kumar", "9876543211", "Bike", "Available"),
        Rider(2, "Bala", "Raj", "9876543212", "Bike", "Available"),
        Rider(3, "Charan", "Das", "9876543213", "Bike", "BUSY"),
        Rider(4, "David", "Roy", "9876543214", "Bike", "Available")
    ]

    distances = {
        1: 5.0,
        2: 2.0,
        3: 1.0,
        4: 4.0
    }

    selected_rider = ConcurrencyDemo.run_with_timestamps(
        "Parallel Rider Matching",
        ConcurrencyDemo.match_rider,
        riders,
        distances,
        10
    )

    if selected_rider:
        print("Selected rider:", selected_rider.get_full_name())
    else:
        print("No eligible rider found.")


if __name__ == "__main__":
    main()