from google import genai
from google.genai import types

from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from backend.schemas.models import TestCaseReport, UserStoryReport


class TestCaseAgent:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_MODEL

    async def run(self, user_stories: UserStoryReport) -> TestCaseReport:
        prompt = f"""You are a QA engineer creating test cases from user stories.

For each user story, create detailed test cases with preconditions, numbered steps,
expected results, priority (high/medium/low), and test_type (functional/regression/compliance).
Link each test case to its user story id.

USER STORIES:
{user_stories.model_dump_json(indent=2)}
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TestCaseReport,
                temperature=0.3,
            ),
        )
        return TestCaseReport.model_validate_json(response.text)
