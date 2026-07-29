export interface Resume {
  id: string;
  file_name: string;
  file_url: string;
  parsed_data: {
    skills?: string[];
    experience_years?: number;
    education?: string[];
    summary?: string;
  } | null;
  is_primary: boolean;
  created_at: string;
}

export type AIProviderName = "gemini" | "openai" | "claude" | "deepseek" | "groq";

export interface MatchScoreResult {
  score: number;
  strengths: string[];
  gaps: string[];
  provider: string;
}

export interface CoverLetterResult {
  cover_letter: string;
  provider: string;
}

export interface ATSScoreResult {
  score: number;
  issues: string[];
  suggestions: string[];
}
