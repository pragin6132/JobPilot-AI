import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { autoApplyService } from "@/services/auto-apply-service";
import type { AutoApplySettingsPayload } from "@/types/auto-apply";

const SETTINGS_KEY = ["auto-apply", "settings"];
const QUEUE_KEY = ["auto-apply", "queue"];
const HISTORY_KEY = ["auto-apply", "history"];

export function useAutoApplySettings() {
  return useQuery({
    queryKey: SETTINGS_KEY,
    queryFn: autoApplyService.getSettings,
  });
}

export function useAutoApplyQueue() {
  return useQuery({
    queryKey: QUEUE_KEY,
    queryFn: autoApplyService.queue,
  });
}

export function useAutoApplyHistory() {
  return useQuery({
    queryKey: HISTORY_KEY,
    queryFn: autoApplyService.history,
  });
}

export function useUpdateAutoApplySettings() {
  const client = useQueryClient();

  return useMutation({
    mutationFn: (payload: AutoApplySettingsPayload) =>
      autoApplyService.updateSettings(payload),

    onSuccess: () =>
      client.invalidateQueries({
        queryKey: SETTINGS_KEY,
      }),
  });
}

export function useSetAutoApplyEnabled() {
  const client = useQueryClient();

  return useMutation({
    mutationFn: autoApplyService.setEnabled,

    onSuccess: () =>
      client.invalidateQueries({
        queryKey: SETTINGS_KEY,
      }),
  });
}

export function useEvaluateAutoApply() {
  const client = useQueryClient();

  return useMutation({
    mutationFn: autoApplyService.evaluate,

    onSuccess: () =>
      Promise.all([
        client.invalidateQueries({
          queryKey: QUEUE_KEY,
        }),
        client.invalidateQueries({
          queryKey: HISTORY_KEY,
        }),
      ]),
  });
}

export function useExecuteAutoApply() {
  const client = useQueryClient();

  return useMutation({
    mutationFn: autoApplyService.execute,

    onSuccess: () =>
      Promise.all([
        client.invalidateQueries({
          queryKey: QUEUE_KEY,
        }),
        client.invalidateQueries({
          queryKey: HISTORY_KEY,
        }),
      ]),
  });
}