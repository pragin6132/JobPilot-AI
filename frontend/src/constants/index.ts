import type { ApplicationStatus } from "@/types/application";

export const APP_NAME = "JobPilot AI";

export const NAV_ITEMS = [
  { label: "Dashboard", href: "/dashboard", icon: "LayoutDashboard" },
  { label: "Jobs", href: "/dashboard/jobs", icon: "Briefcase" },
  { label: "Applications", href: "/dashboard/applications", icon: "ListChecks" },
  { label: "Resume", href: "/dashboard/resume", icon: "FileText" },
  { label: "AI Assistant", href: "/dashboard/ai-assistant", icon: "Sparkles" },
  { label: "Analytics", href: "/dashboard/analytics", icon: "BarChart3" },
  { label: "Auto Apply", href: "/dashboard/auto-apply", icon: "Bot" },
  { label: "Settings", href: "/dashboard/settings", icon: "Settings" },
] as const;

export const APPLICATION_STATUS_CONFIG: Record<ApplicationStatus, { label: string; color: string }> = {
  saved: { label: "Saved", color: "bg-muted text-muted-foreground" },
  applied: { label: "Applied", color: "bg-primary-100 text-primary-700" },
  in_review: { label: "In Review", color: "bg-amber-100 text-amber-700" },
  interview: { label: "Interview", color: "bg-accent-cyan/15 text-accent-cyan" },
  offer: { label: "Offer", color: "bg-accent-emerald/15 text-accent-emerald" },
  rejected: { label: "Rejected", color: "bg-destructive/10 text-destructive" },
  withdrawn: { label: "Withdrawn", color: "bg-muted text-muted-foreground" },
};

export const AI_PROVIDERS = [
  { value: "gemini", label: "Gemini" },
  { value: "openai", label: "OpenAI" },
  { value: "claude", label: "Claude" },
  { value: "deepseek", label: "DeepSeek" },
  { value: "groq", label: "Groq" },
] as const;

export const AUTH_TOKEN_KEY = "jobpilot_access_token";
export const REFRESH_TOKEN_KEY = "jobpilot_refresh_token";
