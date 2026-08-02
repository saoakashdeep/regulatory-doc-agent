import type { UserStory } from "../types";

interface UserStoriesProps {
  stories: UserStory[];
}

export default function UserStories({ stories }: UserStoriesProps) {
  if (stories.length === 0) {
    return <p className="text-sm text-slate-400">No user stories generated yet.</p>;
  }

  return (
    <div className="grid gap-4">
      {stories.map((story) => (
        <article key={story.id} className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
          <div className="flex items-center justify-between gap-3">
            <h3 className="font-semibold text-white">{story.title}</h3>
            <span className="rounded-full bg-indigo-950 px-2 py-1 text-xs text-indigo-300">{story.id}</span>
          </div>
          <p className="mt-3 text-sm text-slate-300">
            As a <span className="text-white">{story.as_a}</span>, I want{" "}
            <span className="text-white">{story.i_want}</span>, so that{" "}
            <span className="text-white">{story.so_that}</span>.
          </p>
          <div className="mt-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Acceptance criteria</p>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-300">
              {story.acceptance_criteria.map((criterion, index) => (
                <li key={`${story.id}-ac-${index}`}>{criterion}</li>
              ))}
            </ul>
          </div>
          {story.linked_changes.length > 0 && (
            <p className="mt-3 text-xs text-slate-400">
              Linked changes: {story.linked_changes.join(", ")}
            </p>
          )}
        </article>
      ))}
    </div>
  );
}
