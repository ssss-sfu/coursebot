from datetime import date, timedelta

import pytest

from src.leetcode.schedule import RAMP, TOPICS, extend, problem_for

START = date(2027, 1, 10)  # a Sunday


def make_problems():
  """Ten problems per tag and difficulty, except backtracking, which has no easy ones."""
  problems = []
  for _, tags in TOPICS:
    for tag in sorted(tags):
      for difficulty in ("Easy", "Medium", "Hard"):
        if tag == "backtracking" and difficulty == "Easy":
          continue
        for i in range(10):
          problems.append({"slug": f"{tag}-{difficulty}-{i}", "difficulty": difficulty, "tags": [tag]})
  return problems


PROBLEMS = make_problems()
SCHEDULE = extend([], PROBLEMS, 98)  # every topic once


def test_every_day_has_a_different_problem():
  slugs = {problem["slug"] for problem in SCHEDULE}
  assert len(SCHEDULE) == 98
  assert len(slugs) == 98


def test_each_week_has_one_topic():
  for week, (topic, tags) in enumerate(TOPICS):
    for problem in SCHEDULE[week * 7 : week * 7 + 7]:
      assert problem["topic"] == topic
      assert tags & set(problem["tags"])


def test_a_week_goes_from_easy_to_hard():
  assert [problem["difficulty"] for problem in SCHEDULE[:7]] == RAMP


def test_mediums_fill_in_when_a_topic_has_no_easy_problems():
  backtracking_week = SCHEDULE[56:63]
  assert [problem["difficulty"] for problem in backtracking_week] == ["Medium"] * 6 + ["Hard"]


def test_extending_keeps_the_days_already_scheduled():
  first_days = SCHEDULE[:10]
  longer = extend(first_days, PROBLEMS, 20, seed=5)
  assert longer[:10] == SCHEDULE[:10]
  assert len(longer) == 30
  assert len({problem["slug"] for problem in longer}) == 30
  assert len(first_days) == 10  # the list passed in is not changed


def test_running_out_of_problems_is_an_error():
  only_one = [{"slug": "two-sum", "difficulty": "Easy", "tags": ["hash-table"]}]
  with pytest.raises(ValueError, match="Hash table"):
    extend([], only_one, 2)


def test_problem_for_a_date():
  assert problem_for(SCHEDULE, START, START) == SCHEDULE[0]
  assert problem_for(SCHEDULE, START, START + timedelta(days=97)) == SCHEDULE[97]


def test_no_problem_outside_the_schedule():
  assert problem_for(SCHEDULE, START, START - timedelta(days=1)) is None
  assert problem_for(SCHEDULE, START, START + timedelta(days=98)) is None
