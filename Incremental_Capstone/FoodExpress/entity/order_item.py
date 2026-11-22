
class OrderItem:

    def __init__(self, order_item_id=0, menu_item=None, quantity=1,
                 order_id=0):
        self.order_item_id = order_item_id
        self.order_id = order_id
        self.menu_item = menu_item
        self.quantity = quantity

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Quantity must be greater than zero.")
        self._quantity = value

    def subtotal(self):
        if self.menu_item is None:
            raise ValueError("Order item must have a menu item.")

        return self.menu_item.price * self.quantity
