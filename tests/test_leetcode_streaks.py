from datetime import date, timedelta

from src.leetcode.streaks import Streak, summarize, week_start

SUNDAY = date(2027, 1, 3)
FRIDAY = date(2027, 1, 8)
STATUS = {"s": "solved", "g": "gave_up", "m": "missed"}


def history(letters, start=SUNDAY):
  """Turn "ssm" into three days in a row: solved, solved, missed."""
  days = []
  for i, letter in enumerate(letters):
    days.append((start + timedelta(days=i), STATUS[letter]))
  return days


def test_weeks_start_on_sunday():
  saturday = date(2027, 1, 9)
  assert week_start(SUNDAY) == SUNDAY
  assert week_start(saturday) == SUNDAY
  assert week_start(date(2027, 1, 10)) == date(2027, 1, 10)


def test_no_history():
  assert summarize([]) == Streak(current=0, best=0, frozen_on=None, misses=0)


def test_each_solve_adds_one():
  assert summarize(history("sss")).current == 3


def test_giving_up_keeps_the_streak():
  assert summarize(history("sg")).current == 1


def test_first_miss_in_a_week_uses_the_freeze():
  assert summarize(history("sm")) == Streak(current=1, best=1, frozen_on=date(2027, 1, 4), misses=1)


def test_second_miss_in_a_week_resets_the_streak():
  assert summarize(history("smm")).current == 0


def test_a_new_week_gives_a_new_freeze():
  # solved Friday, missed Saturday and Sunday: two different weeks, so both are frozen
  assert summarize(history("smm", start=FRIDAY)).current == 1


def test_a_miss_without_a_streak_does_not_use_the_freeze():
  assert summarize(history("m")).frozen_on is None


def test_best_streak_survives_a_reset():
  streak = summarize(history("sssmms"))
  assert streak.current == 1
  assert streak.best == 3


def test_misses_in_a_row_are_counted_until_a_solve():
  assert summarize(history("mmmmmmm")).misses == 7
  assert summarize(history("mmmmmmms")).misses == 0


def test_giving_up_clears_the_misses():
  assert summarize(history("mmg")).misses == 0
