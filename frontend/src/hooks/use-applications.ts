import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { applicationsService } from "@/services/applications-service";
import type { ApplicationCreatePayload, ApplicationUpdatePayload } from "@/types/application";

const APPLICATIONS_KEY = ["applications"];

export function useApplications() {
  return useQuery({
    queryKey: APPLICATIONS_KEY,
    queryFn: applicationsService.list,
  });
}

export function useCreateApplication() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: ApplicationCreatePayload) => applicationsService.create(payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY }),
  });
}

export function useUpdateApplication() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: ApplicationUpdatePayload }) =>
      applicationsService.update(id, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY }),
  });
}

export function useDeleteApplication() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => applicationsService.remove(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY }),
  });
}
