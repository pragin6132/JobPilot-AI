import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { resumeService } from "@/services/resume-service";

const RESUMES_KEY = ["resumes"];

export function useResumes() {
  return useQuery({ queryKey: RESUMES_KEY, queryFn: resumeService.list });
}

export function useUploadResume() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => resumeService.upload(file),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: RESUMES_KEY }),
  });
}

export function useParseResume() {
  return useMutation({
    mutationFn: (resumeId: string) => resumeService.parse(resumeId),
  });
}

export function useATSScore() {
  return useMutation({
    mutationFn: ({ resumeId, jobId }: { resumeId: string; jobId?: string }) => resumeService.atsScore(resumeId, jobId),
  });
}
