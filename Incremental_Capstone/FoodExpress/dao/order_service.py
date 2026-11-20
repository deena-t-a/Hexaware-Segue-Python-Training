from abc import ABC, abstractmethod


class OrderService(ABC):

    @abstractmethod
    def get_order_by_id(self, order_id):
        pass

    @abstractmethod
    def get_all_orders(self):
        pass

    @abstractmethod
    def add_order(self, order_data):
        pass

    @abstractmethod
    def update_order(self, order_data):
        pass

    @abstractmethod
    def delete_order(self, order_id):
        pass