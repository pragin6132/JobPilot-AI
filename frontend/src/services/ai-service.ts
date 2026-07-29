import { apiClient } from "@/services/api-client";
import type { AIProviderName, CoverLetterResult, MatchScoreResult } from "@/types/ai";

export const aiService = {
  async matchScore(resumeId: string, jobId: string, provider?: AIProviderName): Promise<MatchScoreResult> {
    const { data } = await apiClient.post<MatchScoreResult>("/ai/match-score", {
      resume_id: resumeId,
      job_id: jobId,
      provider,
    });
    return data;
  },

  async coverLetter(
    resumeId: string,
    jobId: string,
    tone: "professional" | "enthusiastic" | "concise" = "professional",
    provider?: AIProviderName,
  ): Promise<CoverLetterResult> {
    const { data } = await apiClient.post<CoverLetterResult>("/ai/cover-letter", {
      resume_id: resumeId,
      job_id: jobId,
      tone,
      provider,
    });
    return data;
  },
};
