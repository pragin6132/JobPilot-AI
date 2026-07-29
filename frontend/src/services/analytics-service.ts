import { apiClient } from "@/services/api-client";
import type { ApplicationStatus } from "@/types/application";

export interface ApplicationFunnel {
  funnel: Record<ApplicationStatus, number>;
  total: number;
}

export const analyticsService = {
  async funnel(): Promise<ApplicationFunnel> {
    const { data } = await apiClient.get<ApplicationFunnel>("/analytics/funnel");
    return data;
  },
};
