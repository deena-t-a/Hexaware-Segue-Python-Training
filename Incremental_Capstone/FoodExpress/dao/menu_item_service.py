from abc import ABC, abstractmethod


class MenuItemService(ABC):

    @abstractmethod
    def get_menu_item_by_id(self, menu_item_id):
        pass

    @abstractmethod
    def get_all_menu_items(self):
        pass

    @abstractmethod
    def add_menu_item(self, menu_item_data):
        pass

    @abstractmethod
    def update_menu_item(self, menu_item_data):
        pass

    @abstractmethod
    def delete_menu_item(self, menu_item_id):
        pass