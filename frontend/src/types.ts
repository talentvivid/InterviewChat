export interface Profile {
  name: string;
  target_role: string;
  years_experience: number;
  education: string;
  skills: string[];
  achievements: string[];
  projects: string[];
  current_company: string;
  notice_period: string;
  expected_salary: string;
}

export interface MessageMeta {
  intent: string;
  intent_label: string;
  confidence: number;
  pattern: string;
  mode_used: string;
  style: string;
  signals: string[];
  provider?: string;
  model?: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  text: string;
  meta?: MessageMeta;
  streaming?: boolean;
}

export function emptyProfile(): Profile {
  return {
    name: "",
    target_role: "",
    years_experience: 0,
    education: "",
    skills: [],
    achievements: [],
    projects: [],
    current_company: "",
    notice_period: "",
    expected_salary: "",
  };
}
