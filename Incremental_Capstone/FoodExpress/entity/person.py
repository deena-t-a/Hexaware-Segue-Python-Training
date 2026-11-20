
from abc import ABC, abstractmethod


class Person(ABC):

    def __init__(self, first_name="", last_name="", phone="Not provided"):
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone

    @property
    def first_name(self):
        return self._first_name

    @first_name.setter
    def first_name(self, value):
        self._first_name = value

    @property
    def last_name(self):
        return self._last_name

    @last_name.setter
    def last_name(self, value):
        self._last_name = value

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Phone cannot be blank.")
        self._phone = value.strip()

    @abstractmethod
    def get_full_name(self):
        pass
