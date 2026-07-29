import { useQuery } from "@tanstack/react-query";

import { jobsService } from "@/services/jobs-service";
import type { JobSearchParams } from "@/types/job";

export function useJobSearch(params: JobSearchParams) {
  return useQuery({
    queryKey: ["jobs", params],
    queryFn: () => jobsService.search(params),
    placeholderData: (previous) => previous,
  });
}

export function useJob(jobId: string | undefined) {
  return useQuery({
    queryKey: ["jobs", jobId],
    queryFn: () => jobsService.getById(jobId as string),
    enabled: Boolean(jobId),
  });
}
