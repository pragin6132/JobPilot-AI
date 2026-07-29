import { apiClient } from "@/services/api-client";
import type { Application, ApplicationCreatePayload, ApplicationUpdatePayload } from "@/types/application";

export const applicationsService = {
  async list(): Promise<Application[]> {
    const { data } = await apiClient.get<Application[]>("/applications");
    return data;
  },

  async create(payload: ApplicationCreatePayload): Promise<Application> {
    const { data } = await apiClient.post<Application>("/applications", payload);
    return data;
  },

  async update(id: string, payload: ApplicationUpdatePayload): Promise<Application> {
    const { data } = await apiClient.patch<Application>(`/applications/${id}`, payload);
    return data;
  },

  async remove(id: string): Promise<void> {
    await apiClient.delete(`/applications/${id}`);
  },
};
