export type ApplicationStatus =
  | "saved"
  | "applied"
  | "in_review"
  | "interview"
  | "offer"
  | "rejected"
  | "withdrawn";

export interface Application {
  id: string;
  job_id: string;
  resume_id: string | null;
  status: ApplicationStatus;
  match_score: number | null;
  ats_score: number | null;
  cover_letter: string | null;
  notes: string | null;
  applied_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ApplicationCreatePayload {
  job_id: string;
  resume_id?: string;
  status?: ApplicationStatus;
  notes?: string;
}

export interface ApplicationUpdatePayload {
  status?: ApplicationStatus;
  resume_id?: string;
  cover_letter?: string;
  notes?: string;
}
