class FoodExpressException(Exception):
    """Base exception for the FoodExpress application."""
    pass


class EmptyOrderException(FoodExpressException):
    pass


class RestaurantAtCapacityException(FoodExpressException):
    pass


class RiderUnavailableException(FoodExpressException):
    pass


class InvalidMenuItemException(FoodExpressException):
    pass


class PaymentDeclinedException(FoodExpressException):
    pass


class DeliveryTimeoutException(FoodExpressException):
    pass


class OrderNotFoundException(FoodExpressException):
    pass