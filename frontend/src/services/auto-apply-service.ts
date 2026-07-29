import { apiClient } from "@/services/api-client";
import type {
  AutoApplyEvaluationResult,
  AutoApplyHistoryItem,
  AutoApplyQueueItem,
  AutoApplySettings,
  AutoApplySettingsPayload,
} from "@/types/auto-apply";

export const autoApplyService = {
  async getSettings(): Promise<AutoApplySettings> {
    return (await apiClient.get("/auto-apply/settings")).data;
  },

  async updateSettings(
    payload: AutoApplySettingsPayload
  ): Promise<AutoApplySettings> {
    return (await apiClient.put("/auto-apply/settings", payload)).data;
  },

  async setEnabled(enabled: boolean): Promise<AutoApplySettings> {
    return (
      await apiClient.post(`/auto-apply/${enabled ? "enable" : "disable"}`)
    ).data;
  },

  async evaluate(): Promise<AutoApplyEvaluationResult> {
    return (await apiClient.post("/auto-apply/evaluate")).data;
  },

  async execute(): Promise<{
    processed: number;
    completed: number;
    failed: number;
    manual_review: number;
  }> {
    return (await apiClient.post("/auto-apply/execute")).data;
  },

  async queue(): Promise<AutoApplyQueueItem[]> {
    return (await apiClient.get("/auto-apply/queue")).data;
  },

  async history(): Promise<AutoApplyHistoryItem[]> {
    return (await apiClient.get("/auto-apply/history")).data;
  },
};