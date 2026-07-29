import { apiClient } from "@/services/api-client";
import type { ATSScoreResult, Resume } from "@/types/ai";

export const resumeService = {
  async list(): Promise<Resume[]> {
    const { data } = await apiClient.get<Resume[]>("/resumes");
    return data;
  },

  async upload(file: File): Promise<Resume> {
    const formData = new FormData();
    formData.append("file", file);
    const { data } = await apiClient.post<Resume>("/resumes", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  },

  async parse(resumeId: string) {
    const { data } = await apiClient.post(`/resumes/${resumeId}/parse`);
    return data;
  },

  async atsScore(resumeId: string, jobId?: string): Promise<ATSScoreResult> {
    const { data } = await apiClient.post<ATSScoreResult>("/resumes/ats-score", { resume_id: resumeId, job_id: jobId });
    return data;
  },
};
