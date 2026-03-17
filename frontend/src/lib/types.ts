export type BenchmarkItem = {
  id: string;
  competitor: string;
  role: string;
  partner_type: string;
  journey_stage: string;
  theme: string;
  signal_type: string;
  importance_score: number;
  confidence_score: number;
  source_url?: string;
  evidence_text: string;
};

export type ChangeItem = {
  id: string;
  competitor: string;
  change_summary: string;
  significance_score: number;
  detected_at: string;
};

export type ThemeCount = {
  theme: string;
  count: number;
};

export type Opportunity = {
  title: string;
  theme?: string;
  journey_stage?: string;
  role?: string;
  frequency?: number;
  priority_score: number;
  why_now: string;
  expected_partner_impact: string;
};
