
from typing import Final

TAX_RATE: Final[float] = 0.18

# Intentional type-checking error:
TAX_RATE = 0.20

print(TAX_RATE)
