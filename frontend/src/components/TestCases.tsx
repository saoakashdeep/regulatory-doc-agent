import { Fragment, useState } from "react";
import type { TestCase } from "../types";

interface TestCasesProps {
  testCases: TestCase[];
}

export default function TestCases({ testCases }: TestCasesProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  if (testCases.length === 0) {
    return <p className="text-sm text-slate-400">No test cases generated yet.</p>;
  }

  return (
    <div className="overflow-hidden rounded-xl border border-slate-800">
      <table className="min-w-full divide-y divide-slate-800 text-sm">
        <thead className="bg-slate-900">
          <tr>
            <th className="px-4 py-3 text-left font-medium text-slate-300">ID</th>
            <th className="px-4 py-3 text-left font-medium text-slate-300">Title</th>
            <th className="px-4 py-3 text-left font-medium text-slate-300">Story</th>
            <th className="px-4 py-3 text-left font-medium text-slate-300">Priority</th>
            <th className="px-4 py-3 text-left font-medium text-slate-300">Type</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800 bg-slate-950/60">
          {testCases.map((testCase) => {
            const isExpanded = expandedId === testCase.id;
            return (
              <Fragment key={testCase.id}>
                <tr
                  className="cursor-pointer hover:bg-slate-900/80"
                  onClick={() => setExpandedId(isExpanded ? null : testCase.id)}
                >
                  <td className="px-4 py-3 text-indigo-300">{testCase.id}</td>
                  <td className="px-4 py-3 text-white">{testCase.title}</td>
                  <td className="px-4 py-3 text-slate-300">{testCase.linked_story}</td>
                  <td className="px-4 py-3 capitalize text-slate-300">{testCase.priority}</td>
                  <td className="px-4 py-3 capitalize text-slate-300">{testCase.test_type}</td>
                </tr>
                {isExpanded && (
                  <tr className="bg-slate-900/50">
                    <td colSpan={5} className="px-4 py-4">
                      <div className="grid gap-4 md:grid-cols-3">
                        <div>
                          <p className="text-xs uppercase tracking-wide text-slate-500">Preconditions</p>
                          <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-300">
                            {testCase.preconditions.map((item, index) => (
                              <li key={`${testCase.id}-pre-${index}`}>{item}</li>
                            ))}
                          </ul>
                        </div>
                        <div>
                          <p className="text-xs uppercase tracking-wide text-slate-500">Steps</p>
                          <ol className="mt-2 list-decimal space-y-1 pl-5 text-slate-300">
                            {testCase.steps.map((item, index) => (
                              <li key={`${testCase.id}-step-${index}`}>{item}</li>
                            ))}
                          </ol>
                        </div>
                        <div>
                          <p className="text-xs uppercase tracking-wide text-slate-500">Expected result</p>
                          <p className="mt-2 text-slate-300">{testCase.expected_result}</p>
                        </div>
                      </div>
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
