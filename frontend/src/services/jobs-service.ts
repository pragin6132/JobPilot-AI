import { apiClient } from "@/services/api-client";
import type { Job, JobSearchParams } from "@/types/job";

export const jobsService = {
  async search(params: JobSearchParams): Promise<Job[]> {
    const { data } = await apiClient.get<Job[]>("/jobs", { params });
    return data;
  },

  async getById(jobId: string): Promise<Job> {
    const { data } = await apiClient.get<Job>(`/jobs/${jobId}`);
    return data;
  },
};
