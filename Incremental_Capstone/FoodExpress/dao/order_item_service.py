from abc import ABC, abstractmethod


class OrderItemService(ABC):

    @abstractmethod
    def get_order_item_by_id(self, order_item_id):
        pass

    @abstractmethod
    def get_all_order_items(self):
        pass

    @abstractmethod
    def add_order_item(self, order_item_data):
        pass

    @abstractmethod
    def update_order_item(self, order_item_data):
        pass

    @abstractmethod
    def delete_order_item(self, order_item_id):
        pass