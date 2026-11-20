from abc import ABC, abstractmethod


class RiderService(ABC):

    @abstractmethod
    def get_rider_by_id(self, rider_id):
        pass

    @abstractmethod
    def get_all_riders(self):
        pass

    @abstractmethod
    def add_rider(self, rider_data):
        pass

    @abstractmethod
    def update_rider(self, rider_data):
        pass

    @abstractmethod
    def delete_rider(self, rider_id):
        pass