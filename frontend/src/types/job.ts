export interface Job {
  id: string;
  title: string;
  company: string;
  location: string | null;
  is_remote: boolean;
  description: string;
  requirements: string[] | null;
  skills: string[] | null;
  salary_min: number | null;
  salary_max: number | null;
  currency: string;
  source: string | null;
  source_url: string | null;
  employment_type: string | null;
  posted_at: string | null;
  created_at: string;
}

export interface JobSearchParams {
  query?: string;
  location?: string;
  offset?: number;
  limit?: number;
}
