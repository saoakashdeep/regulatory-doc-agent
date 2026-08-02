export interface ChangeItem {
  section: string;
  text: string;
  impact: string;
  page?: number | null;
}

export interface ModificationItem {
  section: string;
  old_text: string;
  new_text: string;
  change_type: "clarification" | "stricter" | "relaxed";
  impact: string;
  page?: number | null;
}

export interface ChangeReport {
  summary: string;
  additions: ChangeItem[];
  removals: ChangeItem[];
  modifications: ModificationItem[];
}

export interface UserStory {
  id: string;
  title: string;
  as_a: string;
  i_want: string;
  so_that: string;
  acceptance_criteria: string[];
  linked_changes: string[];
}

export interface TestCase {
  id: string;
  linked_story: string;
  title: string;
  preconditions: string[];
  steps: string[];
  expected_result: string;
  priority: "high" | "medium" | "low";
  test_type: "functional" | "regression" | "compliance";
}

export interface PipelineResult {
  year: number;
  previous_year?: number | null;
  message?: string | null;
  changes?: ChangeReport | null;
  user_stories?: { user_stories: UserStory[] } | null;
  test_cases?: { test_cases: TestCase[] } | null;
  status: "stored_only" | "completed" | "error";
}

export interface ProgressEvent {
  stage: string;
  message: string;
  done?: boolean;
}
