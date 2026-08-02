import json

from google import genai
from google.genai import types

from backend.config import BATCH_SIZE, GEMINI_API_KEY, GEMINI_MODEL
from backend.schemas.models import AlignmentResult, ChangeReport


class ComparisonAgent:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_MODEL

    def _build_batch_prompt(
        self,
        alignment: AlignmentResult,
        batch_pairs: list,
        batch_additions: list,
        batch_removals: list,
        previous_year: int,
        current_year: int,
    ) -> str:
        pairs_text = "\n\n".join(
            [
                (
                    f"Section: {pair.old_chunk.section} (page {pair.old_chunk.page})\n"
                    f"Similarity: {pair.similarity}\n"
                    f"OLD ({previous_year}):\n{pair.old_chunk.text}\n"
                    f"NEW ({current_year}):\n{pair.new_chunk.text}"
                )
                for pair in batch_pairs
            ]
        )
        additions_text = "\n\n".join(
            [
                f"Section: {chunk.section} (page {chunk.page})\nNEW ONLY:\n{chunk.text}"
                for chunk in batch_additions
            ]
        )
        removals_text = "\n\n".join(
            [
                f"Section: {chunk.section} (page {chunk.page})\nREMOVED:\n{chunk.text}"
                for chunk in batch_removals
            ]
        )

        return f"""You are a regulatory compliance analyst comparing year-over-year regulatory documents.

Compare the {previous_year} and {current_year} document sections below.
Identify additions, removals, and modifications.
For each item, explain the compliance impact in plain language.
Use change_type as one of: clarification, stricter, relaxed.

MATCHED SECTION PAIRS:
{pairs_text or "None"}

ADDITIONS (present only in {current_year}):
{additions_text or "None"}

REMOVALS (present only in {previous_year}):
{removals_text or "None"}
"""

    async def run(
        self,
        alignment: AlignmentResult,
        previous_year: int,
        current_year: int,
    ) -> ChangeReport:
        if not alignment.matched_pairs and not alignment.additions and not alignment.removals:
            return ChangeReport(
                summary=f"No comparable sections found between {previous_year} and {current_year}.",
            )

        merged = ChangeReport(
            summary="",
            additions=[],
            removals=[],
            modifications=[],
        )

        pair_batches = [
            alignment.matched_pairs[i : i + BATCH_SIZE]
            for i in range(0, len(alignment.matched_pairs), BATCH_SIZE)
        ] or [[]]
        addition_batches = [
            alignment.additions[i : i + BATCH_SIZE]
            for i in range(0, len(alignment.additions), BATCH_SIZE)
        ] or [[]]
        removal_batches = [
            alignment.removals[i : i + BATCH_SIZE]
            for i in range(0, len(alignment.removals), BATCH_SIZE)
        ] or [[]]

        batch_count = max(len(pair_batches), len(addition_batches), len(removal_batches))
        for index in range(batch_count):
            batch_pairs = pair_batches[index] if index < len(pair_batches) else []
            batch_additions = addition_batches[index] if index < len(addition_batches) else []
            batch_removals = removal_batches[index] if index < len(removal_batches) else []

            prompt = self._build_batch_prompt(
                alignment,
                batch_pairs,
                batch_additions,
                batch_removals,
                previous_year,
                current_year,
            )

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ChangeReport,
                    temperature=0.2,
                ),
            )

            batch_report = ChangeReport.model_validate_json(response.text)
            merged.additions.extend(batch_report.additions)
            merged.removals.extend(batch_report.removals)
            merged.modifications.extend(batch_report.modifications)
            if batch_report.summary:
                merged.summary = (
                    f"{merged.summary}\n{batch_report.summary}".strip()
                    if merged.summary
                    else batch_report.summary
                )

        if not merged.summary:
            merged.summary = (
                f"Compared {previous_year} vs {current_year}: "
                f"{len(merged.additions)} additions, {len(merged.removals)} removals, "
                f"{len(merged.modifications)} modifications."
            )

        return merged
