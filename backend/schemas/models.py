from typing import Literal, Optional

from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    id: str
    text: str
    year: int
    page: int
    section: str
    filename: str


class AlignedPair(BaseModel):
    old_chunk: DocumentChunk
    new_chunk: DocumentChunk
    similarity: float


class AlignmentResult(BaseModel):
    matched_pairs: list[AlignedPair]
    additions: list[DocumentChunk]
    removals: list[DocumentChunk]


class ChangeItem(BaseModel):
    section: str
    text: str
    impact: str
    page: Optional[int] = None


class ModificationItem(BaseModel):
    section: str
    old_text: str
    new_text: str
    change_type: Literal["clarification", "stricter", "relaxed"]
    impact: str
    page: Optional[int] = None


class ChangeReport(BaseModel):
    summary: str
    additions: list[ChangeItem] = Field(default_factory=list)
    removals: list[ChangeItem] = Field(default_factory=list)
    modifications: list[ModificationItem] = Field(default_factory=list)


class UserStory(BaseModel):
    id: str
    title: str
    as_a: str
    i_want: str
    so_that: str
    acceptance_criteria: list[str]
    linked_changes: list[str]


class UserStoryReport(BaseModel):
    user_stories: list[UserStory]


class TestCase(BaseModel):
    id: str
    linked_story: str
    title: str
    preconditions: list[str]
    steps: list[str]
    expected_result: str
    priority: Literal["high", "medium", "low"]
    test_type: Literal["functional", "regression", "compliance"]


class TestCaseReport(BaseModel):
    test_cases: list[TestCase]


class PipelineResult(BaseModel):
    year: int
    previous_year: Optional[int] = None
    message: Optional[str] = None
    changes: Optional[ChangeReport] = None
    user_stories: Optional[UserStoryReport] = None
    test_cases: Optional[TestCaseReport] = None
    status: Literal["stored_only", "completed", "error"] = "completed"


class ProgressEvent(BaseModel):
    stage: str
    message: str
    done: bool = False
