import { useMutation, useQuery } from "@tanstack/react-query";

import { aiService } from "@/services/ai-service";
import { analyticsService } from "@/services/analytics-service";
import type { AIProviderName } from "@/types/ai";

export function useMatchScore() {
  return useMutation({
    mutationFn: ({ resumeId, jobId, provider }: { resumeId: string; jobId: string; provider?: AIProviderName }) =>
      aiService.matchScore(resumeId, jobId, provider),
  });
}

export function useCoverLetter() {
  return useMutation({
    mutationFn: ({
      resumeId,
      jobId,
      tone,
      provider,
    }: {
      resumeId: string;
      jobId: string;
      tone?: "professional" | "enthusiastic" | "concise";
      provider?: AIProviderName;
    }) => aiService.coverLetter(resumeId, jobId, tone, provider),
  });
}

export function useApplicationFunnel() {
  return useQuery({ queryKey: ["analytics", "funnel"], queryFn: analyticsService.funnel });
}
