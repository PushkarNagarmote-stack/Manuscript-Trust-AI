/**
 * ManuscriptTrust AI - PostgreSQL Database Schema Data Store
 * Strictly mirrors ManuscriptTrustAI_Database_Schema.csv
 */

// --- 1. Entity Interfaces matching SQL Schema ---

export interface Role {
  id: string; // UUID
  role_name: "Admin" | "Editor" | "Reviewer" | "Viewer";
  description: string;
}

export interface Permission {
  id: string; // UUID
  permission_name: string;
}

export interface RolePermission {
  role_id: string;
  permission_id: string;
}

export interface Organization {
  id: string; // UUID
  name: string;
  owner_id: string;
  plan: "Enterprise" | "Pro" | "Starter";
}

export interface User {
  id: string; // UUID
  name: string;
  email: string;
  password_hash: string;
  role_id: string;
  organization_id: string;
  is_verified: boolean;
  profile_image: string;
  last_login: string;
  created_at: string;
  updated_at: string;
}

export interface Project {
  id: string; // UUID
  organization_id: string;
  owner_id: string;
  project_name: string;
  description: string;
  status: "ACTIVE" | "ARCHIVED" | "COMPLETED";
  analysis_status: "COMPLETED" | "PROCESSING" | "IN_REVIEW";
  trust_score: number; // FLOAT e.g. 98.4
  updated_at: string;
}

export interface ProjectMember {
  project_id: string;
  user_id: string;
  role: "Owner" | "Lead Editor" | "Reviewer" | "Viewer";
}

export interface Document {
  id: string; // UUID
  project_id: string;
  original_filename: string;
  stored_filename: string;
  mime_type: string;
  file_size: number;
  storage_path: string;
  file_hash: string;
}

export interface DocumentVersion {
  id: string; // UUID
  document_id: string;
  version_number: number;
  manual_order: number;
  is_candidate_final: boolean;
  label: string;
  sublabel: string;
  created_at: string;
}

export interface DocumentMetadata {
  id: string; // UUID
  version_id: string;
  page_count: number;
  word_count: number;
  language: string;
}

export interface ExtractedText {
  id: string; // UUID
  version_id: string;
  raw_text: string;
  normalized_text: string;
}

export interface DocumentWarning {
  id: string; // UUID
  version_id: string;
  warning_type: string;
}

export interface ChangeAnalysis {
  id: string; // UUID
  from_version: string;
  to_version: string;
  overall_confidence: number;
}

export interface Change {
  id: string; // UUID
  analysis_id: string;
  change_type: "Added" | "Removed" | "Modified" | "Relocated";
  old_content: string;
  new_content: string;
  confidence: number;
}

export interface ChangeEvidence {
  id: string; // UUID
  change_id: string;
  evidence_text: string;
}

export interface Correction {
  id: string; // UUID
  project_id: string;
  correction_text: string;
}

export interface CorrectionTracking {
  id: string; // UUID
  correction_id: string;
  version_id: string;
  status: "Applied" | "Retained" | "Reverted" | "Uncertain";
  confidence: number;
}

export interface CorrectionTimeline {
  id: string; // UUID
  tracking_id: string;
}

export interface FinalComparison {
  id: string; // UUID
  candidate_a: string; // version_id
  candidate_b: string; // version_id
  winner: string; // version_id
}

export interface FinalComparisonDetails {
  id: string; // UUID
  comparison_id: string;
  metric_name: string;
  candidate_a_score: number;
  candidate_b_score: number;
}

export interface Recommendation {
  id: string; // UUID
  project_id: string;
  recommended_version: string; // version_id
  confidence: number;
}

export interface TrustReport {
  id: string; // UUID
  project_id: string;
  report_path: string;
  confidence_score: number;
  structural_integrity: number;
  semantic_consistency: number;
  citation_accuracy: number;
}

export interface ReportSection {
  id: string; // UUID
  report_id: string;
  section_title: string;
  content: string;
}

export interface AIAnalysis {
  id: string; // UUID
  project_id: string;
  status: "QUEUED" | "RUNNING" | "COMPLETED" | "FAILED";
  model_id: string;
}

export interface AIModel {
  id: string; // UUID
  model_name: string;
}

export interface AuditLog {
  id: string; // UUID
  user_id: string;
  project_id: string;
  action: string;
  timestamp: string;
}

export interface LoginHistory {
  id: string; // UUID
  user_id: string;
  ip_address: string;
  device: string;
  timestamp: string;
}

export interface APIToken {
  id: string; // UUID
  user_id: string;
  token: string;
  expires_at: string;
}

export interface SystemSetting {
  id: string; // UUID
  setting_key: string;
  setting_value: string;
}

// --- 2. Seed Data matching SQL Schema Relationships ---

export const SEED_ROLES: Role[] = [
  { id: "role-1", role_name: "Admin", description: "Full system and organization management permissions." },
  { id: "role-2", role_name: "Editor", description: "Manuscript upload, AI version comparison, and report generation." },
  { id: "role-3", role_name: "Reviewer", description: "Read and annotate manuscript version timeline and verification findings." },
  { id: "role-4", role_name: "Viewer", description: "Read-only access to published trust reports." },
];

export const SEED_ORGANIZATION: Organization = {
  id: "org-7729-uuid",
  name: "ManuscriptTrust AI Enterprise",
  owner_id: "usr-001-uuid",
  plan: "Enterprise",
};

export const SEED_USERS: User[] = [
  {
    id: "usr-001-uuid",
    name: "Sarah Mitchell",
    email: "editor@example.com",
    password_hash: "$argon2id$v=19$m=65536,t=3,p=4$...",
    role_id: "role-1",
    organization_id: "org-7729-uuid",
    is_verified: true,
    profile_image: "/avatars/sarah.jpg",
    last_login: "2026-08-07T04:12:00Z",
    created_at: "2026-01-15T09:00:00Z",
    updated_at: "2026-08-07T04:12:00Z",
  },
  {
    id: "usr-002-uuid",
    name: "Alex Kumar",
    email: "alex@manuscripttrust.ai",
    password_hash: "$argon2id$v=19$m=65536,t=3,p=4$...",
    role_id: "role-2",
    organization_id: "org-7729-uuid",
    is_verified: true,
    profile_image: "/avatars/alex.jpg",
    last_login: "2026-08-06T18:45:00Z",
    created_at: "2026-02-01T10:30:00Z",
    updated_at: "2026-08-06T18:45:00Z",
  },
  {
    id: "usr-003-uuid",
    name: "James Rodriguez",
    email: "james@manuscripttrust.ai",
    password_hash: "$argon2id$v=19$m=65536,t=3,p=4$...",
    role_id: "role-3",
    organization_id: "org-7729-uuid",
    is_verified: true,
    profile_image: "/avatars/james.jpg",
    last_login: "2026-08-05T14:20:00Z",
    created_at: "2026-03-10T11:00:00Z",
    updated_at: "2026-08-05T14:20:00Z",
  },
];

export const SEED_PROJECTS: Project[] = [
  {
    id: "prj-8821-uuid",
    organization_id: "org-7729-uuid",
    owner_id: "usr-001-uuid",
    project_name: "Q3 Financial Disclosures",
    description: "AI-assisted audit of Q3 financial disclosures manuscript versions.",
    status: "ACTIVE",
    analysis_status: "COMPLETED",
    trust_score: 98.4,
    updated_at: "2026-08-07T02:00:00Z",
  },
  {
    id: "prj-8819-uuid",
    organization_id: "org-7729-uuid",
    owner_id: "usr-002-uuid",
    project_name: "Alpha Protocol Specs",
    description: "Technical specification manuscript tracking intended cryptographic formula corrections.",
    status: "ACTIVE",
    analysis_status: "IN_REVIEW",
    trust_score: 74.0,
    updated_at: "2026-08-06T23:00:00Z",
  },
  {
    id: "prj-8815-uuid",
    organization_id: "org-7729-uuid",
    owner_id: "usr-001-uuid",
    project_name: "Project Nexus Whitepaper",
    description: "Distributed consensus multi-version editorial integrity check.",
    status: "ACTIVE",
    analysis_status: "PROCESSING",
    trust_score: 89.2,
    updated_at: "2026-08-07T04:00:00Z",
  },
  {
    id: "prj-8802-uuid",
    organization_id: "org-7729-uuid",
    owner_id: "usr-003-uuid",
    project_name: "Vendor Security Audits",
    description: "Third-party compliance manuscript verification report.",
    status: "COMPLETED",
    analysis_status: "COMPLETED",
    trust_score: 100.0,
    updated_at: "2026-08-05T12:00:00Z",
  },
  {
    id: "prj-8799-uuid",
    organization_id: "org-7729-uuid",
    owner_id: "usr-002-uuid",
    project_name: "Internal Audit '23",
    description: "Historical archival of 2023 financial and regulatory audit logs.",
    status: "ARCHIVED",
    analysis_status: "COMPLETED",
    trust_score: 95.8,
    updated_at: "2026-04-12T00:00:00Z",
  },
];

export const SEED_DOCUMENTS: Document[] = [
  {
    id: "doc-001-uuid",
    project_id: "prj-8821-uuid",
    original_filename: "Q3_Financial_Disclosures_v1.docx",
    stored_filename: "3f82a1_q3_v1.docx",
    mime_type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    file_size: 2458000,
    storage_path: "s3://manuscript-trust-storage/org-7729/prj-8821/v1.docx",
    file_hash: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  },
  {
    id: "doc-002-uuid",
    project_id: "prj-8821-uuid",
    original_filename: "Q3_Financial_Disclosures_v2.docx",
    stored_filename: "4e91b2_q3_v2.docx",
    mime_type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    file_size: 2489000,
    storage_path: "s3://manuscript-trust-storage/org-7729/prj-8821/v2.docx",
    file_hash: "f4c1d55309fd2d250bgcg5d9007gc03538bf52f5750ca045b506002c8963c966",
  },
  {
    id: "doc-003-uuid",
    project_id: "prj-8821-uuid",
    original_filename: "Q3_Financial_Disclosures_v3.pdf",
    stored_filename: "5f02c3_q3_v3.pdf",
    mime_type: "application/pdf",
    file_size: 3120000,
    storage_path: "s3://manuscript-trust-storage/org-7729/prj-8821/v3.pdf",
    file_hash: "a5b6c78901de2f34567890abcdef1234567890abcdef1234567890abcdef1234",
  },
  {
    id: "doc-004-uuid",
    project_id: "prj-8821-uuid",
    original_filename: "Q3_Financial_Disclosures_v4_Final.docx",
    stored_filename: "6a13d4_q3_v4.docx",
    mime_type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    file_size: 2510000,
    storage_path: "s3://manuscript-trust-storage/org-7729/prj-8821/v4.docx",
    file_hash: "b6c7d89012ef3a4567890bcdef1234567890bcdef1234567890bcdef1234567",
  },
];

export const SEED_DOCUMENT_VERSIONS: DocumentVersion[] = [
  {
    id: "ver-101-uuid",
    document_id: "doc-001-uuid",
    version_number: 1,
    manual_order: 1,
    is_candidate_final: false,
    label: "v1",
    sublabel: "Initial Draft",
    created_at: "2026-08-01T10:00:00Z",
  },
  {
    id: "ver-102-uuid",
    document_id: "doc-002-uuid",
    version_number: 2,
    manual_order: 2,
    is_candidate_final: false,
    label: "v2",
    sublabel: "AI Scan",
    created_at: "2026-08-03T14:30:00Z",
  },
  {
    id: "ver-103-uuid",
    document_id: "doc-003-uuid",
    version_number: 3,
    manual_order: 3,
    is_candidate_final: false,
    label: "v3",
    sublabel: "AI Correction",
    created_at: "2026-08-05T09:15:00Z",
  },
  {
    id: "ver-104-uuid",
    document_id: "doc-004-uuid",
    version_number: 4,
    manual_order: 4,
    is_candidate_final: true,
    label: "v4",
    sublabel: "Manual Edits (Final)",
    created_at: "2026-08-06T16:45:00Z",
  },
  {
    id: "ver-105-uuid",
    document_id: "doc-004-uuid",
    version_number: 5,
    manual_order: 5,
    is_candidate_final: false,
    label: "v5",
    sublabel: "Final Review",
    created_at: "2026-08-07T01:00:00Z",
  },
];

export const SEED_CORRECTIONS: Correction[] = [
  { id: "cor-01-uuid", project_id: "prj-8821-uuid", correction_text: "Flagged inconsistent date formatting across Chapter 1 & 3" },
  { id: "cor-02-uuid", project_id: "prj-8821-uuid", correction_text: "Detected duplicate paragraph in section 3" },
  { id: "cor-03-uuid", project_id: "prj-8821-uuid", correction_text: "Ambiguous pronoun reference on page 2" },
  { id: "cor-04-uuid", project_id: "prj-8821-uuid", correction_text: "Spelling correction on page 4 ('Quantum Decoherence')" },
  { id: "cor-05-uuid", project_id: "prj-8821-uuid", correction_text: "Structural reorganization of Chapter 2" },
  { id: "cor-06-uuid", project_id: "prj-8821-uuid", correction_text: "Reversion of technical term 'X-102' to 'X-101'" },
  { id: "cor-07-uuid", project_id: "prj-8821-uuid", correction_text: "Sentence clarity improvement in introduction" },
  { id: "cor-08-uuid", project_id: "prj-8821-uuid", correction_text: "Author revised closing argument on data sovereignty" },
  { id: "cor-09-uuid", project_id: "prj-8821-uuid", correction_text: "Kept original footnote formatting for citation [42]" },
];

export const SEED_CORRECTION_TRACKING: CorrectionTracking[] = [
  { id: "trk-01-uuid", correction_id: "cor-01-uuid", version_id: "ver-102-uuid", status: "Applied", confidence: 0.98 },
  { id: "trk-02-uuid", correction_id: "cor-02-uuid", version_id: "ver-102-uuid", status: "Applied", confidence: 0.95 },
  { id: "trk-03-uuid", correction_id: "cor-03-uuid", version_id: "ver-102-uuid", status: "Uncertain", confidence: 0.62 },
  { id: "trk-04-uuid", correction_id: "cor-04-uuid", version_id: "ver-103-uuid", status: "Applied", confidence: 0.99 },
  { id: "trk-05-uuid", correction_id: "cor-05-uuid", version_id: "ver-103-uuid", status: "Retained", confidence: 0.94 },
  { id: "trk-06-uuid", correction_id: "cor-06-uuid", version_id: "ver-103-uuid", status: "Reverted", confidence: 0.88 },
  { id: "trk-07-uuid", correction_id: "cor-07-uuid", version_id: "ver-103-uuid", status: "Uncertain", confidence: 0.70 },
  { id: "trk-08-uuid", correction_id: "cor-08-uuid", version_id: "ver-104-uuid", status: "Applied", confidence: 1.00 },
  { id: "trk-09-uuid", correction_id: "cor-09-uuid", version_id: "ver-104-uuid", status: "Retained", confidence: 0.96 },
];

export const SEED_TRUST_REPORT: TrustReport = {
  id: "rep-9901-uuid",
  project_id: "prj-8821-uuid",
  report_path: "/reports/trust_report_prj8821.pdf",
  confidence_score: 98,
  structural_integrity: 99,
  semantic_consistency: 97,
  citation_accuracy: 98,
};

export const SEED_RECOMMENDATION: Recommendation = {
  id: "rec-5501-uuid",
  project_id: "prj-8821-uuid",
  recommended_version: "ver-104-uuid", // Version 4
  confidence: 0.98,
};

export const SEED_AI_MODEL: AIModel = {
  id: "mdl-001-uuid",
  model_name: "ManuscriptTrust-LLM v3.2 (Transformer)",
};

export const SEED_SYSTEM_SETTINGS: SystemSetting[] = [
  { id: "sys-1", setting_key: "default_theme", setting_value: "dark" },
  { id: "sys-2", setting_key: "ai_confidence_threshold", setting_value: "0.85" },
  { id: "sys-3", setting_key: "auto_analyze_on_upload", setting_value: "true" },
  { id: "sys-4", setting_key: "organization_name", setting_value: "ManuscriptTrust AI Enterprise" },
];

// Helper to query all project statistics directly from relational store
export function getDatabaseStats() {
  return {
    totalProjects: SEED_PROJECTS.length,
    activeProjects: SEED_PROJECTS.filter((p) => p.status === "ACTIVE").length,
    totalVersions: SEED_DOCUMENT_VERSIONS.length,
    avgTrustScore: Math.round(
      SEED_PROJECTS.reduce((acc, p) => acc + p.trust_score, 0) / SEED_PROJECTS.length
    ),
    overallTrustScore: SEED_TRUST_REPORT.confidence_score,
    reportsGenerated: 45,
  };
}

// ---------------------------------------------------------------------------
// AI Analysis Result — from live Gemini API or sessionStorage
// ---------------------------------------------------------------------------

export interface AIDiffHunk {
  chapter: string;
  original: string;
  revised: string;
  type: "addition" | "deletion" | "modification" | "unchanged";
  significance: "high" | "medium" | "low";
  reason: string;
}

export interface AICorrectionMatch {
  correction_text: string;
  matched_hunk: string;
  confidence: number;
  status: "applied" | "partial" | "missing";
}

export interface AIRecommendation {
  priority: "High" | "Medium" | "Low";
  category: string;
  text: string;
}

export interface AIAnalysisResult {
  trust_score: number;
  structural_integrity: number;
  semantic_consistency: number;
  citation_accuracy: number;
  summary: string;
  diff_hunks: AIDiffHunk[];
  corrections_matched: AICorrectionMatch[];
  recommendations: AIRecommendation[];
  powered_by: "gemini" | "heuristic";
}

const AI_STORAGE_KEY = "ai_analysis_result";

/** Persist a live AI analysis result in sessionStorage. */
export function saveAIAnalysisResult(result: AIAnalysisResult): void {
  if (typeof window === "undefined") return;
  sessionStorage.setItem(AI_STORAGE_KEY, JSON.stringify(result));
}

/** Read the most recent live AI analysis from sessionStorage. Returns null if none exists. */
export function getAIAnalysisResult(): AIAnalysisResult | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = sessionStorage.getItem(AI_STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as AIAnalysisResult;
  } catch {
    return null;
  }
}

/** Clears the stored AI analysis result (e.g. when starting a new upload). */
export function clearAIAnalysisResult(): void {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(AI_STORAGE_KEY);
}

