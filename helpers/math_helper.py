import math


def is_int_number(value: str) -> bool:
  try:
    return math.isfinite(int(value))
  except (ValueError, TypeError):
    return False


def is_number(value: str) -> bool:
  try:
    return math.isfinite(float(value))
  except (ValueError, TypeError):
    return False