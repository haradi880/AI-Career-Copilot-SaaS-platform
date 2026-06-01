export type TokenResponse = {
  access_token: string;
  refresh_token: string;
  token_type: string;
};

export type UserResponse = {
  id: string;
  email: string;
  full_name: string;
  organization_id: string;
  role: string;
};

export type Job = {
  id: string;
  created_at: string;
  updated_at: string;
  organization_id: string;
  source: string;
  title: string;
  company: string;
  description: string;
  location?: string;
  url: string;
  salary?: string;
  posted_date?: string;
  status: string;
};

export type CareerProfile = {
  id: string;
  career_profile_json: Record<string, unknown>;
};

export type OutreachDraft = {
  id: string;
  channel: string;
  subject?: string;
  body: string;
  status: string;
  job_id?: string;
};

export type AnalyticsSummary = {
  jobs_discovered: number;
  jobs_reviewed: number;
  applications_tracked: number;
  outreach_drafts_created: number;
  responses_received: number;
  interview_pipeline: number;
};

export type JobUnderstanding = {
  id: string;
  job_id: string;
  skills_json: string[];
  experience?: string;
  salary?: string;
  sponsorship?: string;
  remote: boolean;
  analysis_json: Record<string, unknown>;
};

export type MatchDecision = {
  score: number;
  confidence: number;
  action: string;
  reason: string;
  factors: Record<string, unknown>;
};

export type ApprovalItem = {
  id: string;
  action_type: string;
  status: string;
  payload_json: Record<string, unknown>;
  created_at: string;
};

export type LinkedInSearchResponse = {
  jobs_saved: number;
  jobs: Array<{ title: string; company: string; location?: string; url: string }>;
  screenshot_path?: string;
  mode: string;
};

export type ResumeDocument = {
  id: string;
  filename: string;
  content_type: string;
  extracted_profile_json: {
    status?: string;
    skills?: string[];
    text_preview?: string;
  };
  created_at: string;
};
