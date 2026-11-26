"""Small shared schema types.

File: backend/app/schemas/common.py
"""
from decimal import Decimal
from typing import Annotated

from pydantic import PlainSerializer

# Money is a Decimal inside Python (exact arithmetic, no 0.1 + 0.2 surprises),
# but is sent to the browser as a plain JSON number, which JavaScript can use directly.
Money = Annotated[Decimal, PlainSerializer(float, return_type=float, when_used="json")]
