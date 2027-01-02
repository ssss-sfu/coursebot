from datetime import date, timedelta
from typing import NamedTuple


class Streak(NamedTuple):
  current: int
  best: int
  frozen_on: date | None
  misses: int


# returns the sunday on or before day
def week_start(day: date) -> date:
  return day - timedelta(days=(day.weekday() + 1) % 7)


def summarize(history: list[tuple[date, str]]) -> Streak:
  current = 0
  best = 0
  frozen_on = None
  misses = 0

  for day, status in history:
    if status == 'solved':
      current += 1
      best = max(best, current)
      misses = 0
    if status == 'gave_up':
      misses = 0
    if status == 'missed':
      misses += 1
      freeze_used = frozen_on is not None and week_start(frozen_on) == week_start(day)
      if current > 0 and not freeze_used:
        frozen_on = day
      else:
        current = 0
  return Streak(current, best, frozen_on, misses)
