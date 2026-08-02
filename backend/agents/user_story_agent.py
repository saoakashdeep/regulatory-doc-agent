from google import genai
from google.genai import types

from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from backend.schemas.models import ChangeReport, UserStoryReport


class UserStoryAgent:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_MODEL

    async def run(self, change_report: ChangeReport) -> UserStoryReport:
        prompt = f"""You are a business analyst translating regulatory changes into user stories.

Given the regulatory change report below, create user stories for system or process updates.
Each story must follow: As a [role], I want [goal], so that [benefit].
Include acceptance criteria and link each story to the relevant change sections.

CHANGE REPORT:
{change_report.model_dump_json(indent=2)}
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=UserStoryReport,
                temperature=0.3,
            ),
        )
        return UserStoryReport.model_validate_json(response.text)
