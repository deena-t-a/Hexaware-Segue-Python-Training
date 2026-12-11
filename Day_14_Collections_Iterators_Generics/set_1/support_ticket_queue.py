from dataclasses import dataclass
from datetime import datetime
from collections import Counter, defaultdict
from operator import attrgetter
import heapq
from typing import Iterator


# ---------------------------------------------------------
# TICKET DATA CLASS
# ---------------------------------------------------------

@dataclass
class Ticket:
    ticket_no: str
    user: str
    summary: str
    category: str
    priority: int
    created_at: datetime
    resolved: bool

    def __str__(self) -> str:
        status = "Resolved" if self.resolved else "Open"

        return (
            f"{self.ticket_no} | "
            f"{self.user:<10} | "
            f"{self.category:<12} | "
            f"P{self.priority} | "
            f"{self.created_at:%Y-%m-%d %H:%M} | "
            f"{status:<8} | "
            f"{self.summary}"
        )


# ---------------------------------------------------------
# LOAD TICKETS FROM TEST DATA
# ---------------------------------------------------------

def load_tickets(filename: str) -> list[Ticket]:
    tickets = []

    with open(filename, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("|")

            if len(parts) != 7:
                raise ValueError(
                    f"Invalid data at line {line_number}: {line}"
                )

            ticket_no, user, summary, category, priority, created, resolved = (
                part.strip() for part in parts
            )

            tickets.append(
                Ticket(
                    ticket_no=ticket_no,
                    user=user,
                    summary=summary,
                    category=category,
                    priority=int(priority),
                    created_at=datetime.strptime(
                        created, "%Y-%m-%d %H:%M"
                    ),
                    resolved=resolved.upper() == "Y"
                )
            )

    return tickets


# ---------------------------------------------------------
# TASK 1: REMOVE DUPLICATES USING A SET
# ---------------------------------------------------------

def remove_duplicates(tickets: list[Ticket]) -> list[Ticket]:
    """
    Duplicate identity:
    Same normalized user and same normalized summary.

    Keep the earliest created ticket.
    If creation times are equal, keep the lower ticket number.
    """

    seen: set[tuple[str, str]] = set()
    unique_tickets = []

    # Sorting first ensures the earliest ticket is encountered first.
    ordered = sorted(
        tickets,
        key=lambda ticket: (
            ticket.created_at,
            ticket.ticket_no
        )
    )

    for ticket in ordered:
        identity = (
            ticket.user.casefold().strip(),
            ticket.summary.casefold().strip()
        )

        if identity not in seen:
            seen.add(identity)
            unique_tickets.append(ticket)

    return unique_tickets


# ---------------------------------------------------------
# TASK 2: SORT TICKETS
# ---------------------------------------------------------

def sort_tickets(tickets: list[Ticket]) -> list[Ticket]:

    # Priority descending, then created time ascending,
    # then ticket number ascending.
    return sorted(
        tickets,
        key=lambda ticket: (
            -ticket.priority,
            ticket.created_at,
            ticket.ticket_no
        )
    )


def sort_using_attrgetter(tickets: list[Ticket]) -> list[Ticket]:
    """
    Demonstrates operator.attrgetter for sorting by
    multiple attributes in ascending order.
    """

    return sorted(
        tickets,
        key=attrgetter("created_at", "ticket_no")
    )


# ---------------------------------------------------------
# TASK 3: PRIORITY QUEUE USING HEAPQ
# ---------------------------------------------------------

def create_priority_queue(
    tickets: list[Ticket]
) -> list[tuple[int, datetime, str, Ticket]]:

    heap = []

    for ticket in tickets:
        # Negative priority means higher priority is served first.
        # Creation time and ticket number break priority ties.
        heapq.heappush(
            heap,
            (
                -ticket.priority,
                ticket.created_at,
                ticket.ticket_no,
                ticket
            )
        )

    return heap


def serve_tickets(
    heap: list[tuple[int, datetime, str, Ticket]]
) -> list[Ticket]:

    served = []

    while heap:
        _, _, _, ticket = heapq.heappop(heap)
        served.append(ticket)

    return served


# ---------------------------------------------------------
# TASK 4: COUNTER AND DEFAULTDICT REPORTS
# ---------------------------------------------------------

def category_report(tickets: list[Ticket]) -> Counter[str]:
    return Counter(ticket.category for ticket in tickets)


def user_report(
    tickets: list[Ticket]
) -> defaultdict[str, int]:

    counts: defaultdict[str, int] = defaultdict(int)

    for ticket in tickets:
        counts[ticket.user] += 1

    return counts


# ---------------------------------------------------------
# TASK 5: CUSTOM ITERATOR
# ---------------------------------------------------------

class UnresolvedTicketIterator:
    """Iterator that yields only unresolved tickets."""

    def __init__(self, tickets: list[Ticket]) -> None:
        self.tickets = tickets
        self.index = 0

    def __iter__(self) -> "UnresolvedTicketIterator":
        return self

    def __next__(self) -> Ticket:
        while self.index < len(self.tickets):
            ticket = self.tickets[self.index]
            self.index += 1

            if not ticket.resolved:
                return ticket

        raise StopIteration


# ---------------------------------------------------------
# DISPLAY HELPERS
# ---------------------------------------------------------


def display_tickets(title: str, tickets: list[Ticket]) -> None:
    print(f"\n{title}")
    print("-" * 80)

    ticket_numbers = [ticket.ticket_no for ticket in tickets]

    for start in range(0, len(ticket_numbers), 5):
        print(", ".join(ticket_numbers[start:start + 5]))

    print(f"Total displayed: {len(tickets)}")



# ---------------------------------------------------------
# MAIN PROGRAM
# ---------------------------------------------------------

def main() -> None:

    tickets = load_tickets("test_data.txt")

    print("=" * 115)
    print("SUPPORT TICKET QUEUE MANAGEMENT SYSTEM")
    print("=" * 115)

    print(f"\nTotal tickets loaded: {len(tickets)}")

    # TASK 1
    unique_tickets = remove_duplicates(tickets)

    print("\nTASK 1: DUPLICATE REMOVAL")
    print("-" * 60)
    print(f"Original ticket count : {len(tickets)}")
    print(f"Unique ticket count   : {len(unique_tickets)}")
    print(f"Duplicate count       : {len(tickets) - len(unique_tickets)}")

    display_tickets("UNIQUE TICKETS (EARLIEST DUPLICATE KEPT)", unique_tickets)

    # TASK 2
    sorted_tickets = sort_tickets(unique_tickets)

    display_tickets(
        "TASK 2: SORTED BY PRIORITY, CREATION TIME AND TICKET NUMBER",
        sorted_tickets
    )

    # Demonstrate attrgetter separately
    chronological = sort_using_attrgetter(unique_tickets)

    display_tickets(
        "TASK 2: CHRONOLOGICAL ORDER USING OPERATOR.ATTRGETTER",
        chronological
    )

    # TASK 3
    priority_heap = create_priority_queue(unique_tickets)
    served_tickets = serve_tickets(priority_heap)

    display_tickets(
        "TASK 3: HEAPQ PRIORITY SERVICE ORDER",
        served_tickets
    )

    # TASK 4
    print("\nTASK 4: TICKETS PER CATEGORY USING COUNTER")
    print("-" * 60)

    categories = category_report(unique_tickets)

    for category, count in sorted(categories.items()):
        print(f"{category:<15}: {count}")

    print("\nTASK 4: TICKETS PER USER USING DEFAULTDICT")
    print("-" * 60)

    users = user_report(unique_tickets)

    for user, count in sorted(users.items()):
        print(f"{user:<15}: {count}")

    # TASK 5
    print("\nTASK 5: UNRESOLVED TICKETS USING CUSTOM ITERATOR")
    print("-" * 60)

    unresolved_iterator = UnresolvedTicketIterator(unique_tickets)

    unresolved_count = 0

    for ticket in unresolved_iterator:
        print(ticket)
        unresolved_count += 1

    print(f"\nTotal unresolved tickets: {unresolved_count}")
    print(f"Total resolved tickets  : {len(unique_tickets) - unresolved_count}")

    print("\n" + "=" * 115)
    print("END OF SUPPORT TICKET REPORT")
    print("=" * 115)


if __name__ == "__main__":
    main()
