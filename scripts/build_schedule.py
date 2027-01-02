# downloads leetcode's free problems and adds a year of dailies to the schedule.
# Run from the repo root with `python -m scripts.build_schedule`

import asyncio
import json
from pathlib import Path

import aiohttp

from src.leetcode.schedule import TOPICS, extend

URL = "https://leetcode.com/graphql"
PAGE_SIZE = 100
DAYS_TO_ADD = 364

DATA_FOLDER = Path("src/leetcode/data")
PROBLEMS_FILE = DATA_FOLDER / "problems.json"
SCHEDULE_FILE = DATA_FOLDER / "schedule.json"

QUERY = """
query($skip: Int!, $limit: Int!) {
  questionList(categorySlug: "", limit: $limit, skip: $skip, filters: {}) {
    data { titleSlug title questionFrontendId difficulty isPaidOnly topicTags { slug } }
  }
}
"""


async def download_questions() -> list[dict]:
  questions = []
  timeout = aiohttp.ClientTimeout(total=30)
  async with aiohttp.ClientSession(raise_for_status=True, timeout=timeout) as session:
    skip = 0
    while True:
      body = {"query": QUERY, "variables": {"skip": skip, "limit": PAGE_SIZE}}
      async with session.post(URL, json=body) as response:
        result = await response.json()

      page = result["data"]["questionList"]["data"]
      if not page:
        return questions
      questions.extend(page)
      skip += PAGE_SIZE


def clean_questions(questions: list[dict]) -> list[dict]:
  wanted_tags = set()
  for _, tags in TOPICS:
    wanted_tags.update(tags)

  # by slug so a problem sent twice is only kept once
  problems = {}
  for question in questions:
    if question["isPaidOnly"]:
      continue

    tags = [tag["slug"] for tag in question["topicTags"]]
    if not wanted_tags & set(tags):
      continue

    slug = question["titleSlug"]
    problems[slug] = {
      "slug": slug,
      "number": question["questionFrontendId"],
      "title": question["title"],
      "difficulty": question["difficulty"],
      "tags": tags,
    }
  return list(problems.values())


def main() -> None:
  questions = asyncio.run(download_questions())
  problems = clean_questions(questions)

  schedule = []
  if SCHEDULE_FILE.exists():
    schedule = json.loads(SCHEDULE_FILE.read_text())
  schedule = extend(schedule, problems, DAYS_TO_ADD)

  DATA_FOLDER.mkdir(parents=True, exist_ok=True)
  PROBLEMS_FILE.write_text(json.dumps(problems, indent=2))
  SCHEDULE_FILE.write_text(json.dumps(schedule, indent=2))
  print(f"Saved {len(problems)} problems and {len(schedule)} days")


if __name__ == "__main__":
  main()
