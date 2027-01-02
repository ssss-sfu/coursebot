import random
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

VANCOUVER = ZoneInfo("America/Vancouver")
POST_HOUR = 10  # new dailies start at 10am PDT

TOPICS = [
  ("Hash table", {"hash-table"}),
  ("Two pointers", {"two-pointers"}),
  ("Sliding window", {"sliding-window"}),
  ("Stack", {"stack"}),
  ("Binary search", {"binary-search"}),
  ("Linked list", {"linked-list"}),
  ("Trees", {"tree"}),
  ("Heap", {"heap-priority-queue"}),
  ("Backtracking", {"backtracking"}),
  ("Graphs", {"graph", "union-find"}),
  ("Dynamic programming", {"dynamic-programming"}),
  ("Greedy", {"greedy"}),
  ("Prefix sum", {"prefix-sum"}),
  ("Bit manipulation", {"bit-manipulation"}),
]

RAMP = ["Easy"] * 3 + ["Medium"] * 3 + ["Hard"]  # Sunday to Saturday


# The first problem with this difficulty, or None if there isnt one
def pick_problem(options: list[dict], difficulty: str) -> dict | None:
  for problem in options:
    if problem["difficulty"] == difficulty:
      return problem
  return None


# return the schedule with more days added to the end, days already in it will never change.
def extend(schedule: list[dict], problems: list[dict], days: int, seed: int = 0) -> list[dict]:
  new_schedule = list(schedule)
  used = {problem["slug"] for problem in schedule}

  shuffled = list(problems)
  random.Random(seed).shuffle(shuffled)
  first_day = len(schedule)

  for day in range(first_day, first_day + days):
    week = day // 7
    topic, tags = TOPICS[week % len(TOPICS)]
    difficulty = RAMP[day % 7]

    options = []
    for problem in shuffled:
      has_topic_tag = bool(tags & set(problem["tags"]))
      if has_topic_tag and problem["slug"] not in used:
        options.append(problem)
    if not options:
      raise ValueError(f"No problems left for {topic}")

    chosen = pick_problem(options, difficulty)
    if chosen is None:
      chosen = pick_problem(options, "Medium")
    if chosen is None:
      chosen = options[0]

    used.add(chosen["slug"])
    new_schedule.append({**chosen, "topic": topic})
  return new_schedule


def problem_for(schedule: list[dict], start: date, day: date) -> dict | None:
  index = (day - start).days
  if index < 0 or index >= len(schedule):
    return None
  return schedule[index]


# which day's problem is active, before 10am PDT, it's the previous day's problem.
def daily_date(now: datetime) -> date:
  local = now.astimezone(VANCOUVER)
  if local.hour < POST_HOUR:
    return local.date() - timedelta(days=1)
  return local.date()
