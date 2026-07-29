export type AutoApplyQueueStatus = "pending" | "skipped" | "processing" | "completed" | "failed" | "manual_review";

export interface AutoApplySettings {
  id: string;
  user_id: string;
  resume_id: string | null;
  enabled: boolean;
  minimum_match_score: number;
  minimum_ats_score: number;
  preferred_titles: string[];
  preferred_locations: string[];
  remote_only: boolean;
  daily_application_limit: number;
  created_at: string;
  updated_at: string;
}

export type AutoApplySettingsPayload = Pick<AutoApplySettings, "resume_id" | "minimum_match_score" | "minimum_ats_score" | "preferred_titles" | "preferred_locations" | "remote_only" | "daily_application_limit">;

export interface AutoApplyQueueItem {
  id: string;
  job_id: string;
  job_title: string;
  company: string;
  source_url: string | null;
  status: AutoApplyQueueStatus;
  match_score: number | null;
  ats_score: number | null;
  skip_reason: string | null;
  queued_at: string;
  processed_at: string | null;
}

export interface AutoApplyHistoryItem {
  id: string;
  job_id: string;
  job_title: string;
  company: string;
  event: string;
  status: AutoApplyQueueStatus;
  reason: string | null;
  match_score: number | null;
  ats_score: number | null;
  created_at: string;
}

export interface AutoApplyEvaluationResult { evaluated: number; queued: number; skipped: number }
