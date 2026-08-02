import axios from "axios";
import type { PipelineResult } from "./types";

const client = axios.create({
  baseURL: "/api",
});

export async function fetchYears(): Promise<number[]> {
  const response = await client.get<{ years: number[] }>("/years");
  return response.data.years;
}

export async function fetchComparison(year: number): Promise<PipelineResult> {
  const response = await client.get<PipelineResult>(`/compare/${year}`);
  return response.data;
}

export async function uploadDocument(
  year: number,
  file: File,
  overwrite: boolean,
  onProgress: (stage: string, message: string) => void,
): Promise<PipelineResult> {
  const formData = new FormData();
  formData.append("year", String(year));
  formData.append("file", file);
  formData.append("overwrite", String(overwrite));

  const response = await fetch("/api/upload", {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || "Upload failed");
  }

  const reader = response.body?.getReader();
  if (!reader) {
    throw new Error("No response stream available");
  }

  const decoder = new TextDecoder();
  let buffer = "";
  let finalResult: PipelineResult | null = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";

    for (const part of parts) {
      const line = part.trim();
      if (!line.startsWith("data:")) continue;
      const payload = line.slice(5).trim();
      try {
        const parsed = JSON.parse(payload);
        if (parsed.stage && parsed.message) {
          onProgress(parsed.stage, parsed.message);
        }
        if (parsed.result) {
          finalResult = parsed.result as PipelineResult;
        }
      } catch {
        // Ignore malformed chunks
      }
    }
  }

  if (!finalResult) {
    throw new Error("Pipeline finished without a result");
  }

  return finalResult;
}

export async function checkHealth(): Promise<boolean> {
  const response = await client.get<{ status: string; gemini_configured: boolean }>("/health");
  return response.data.status === "ok";
}
