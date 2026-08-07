"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Sparkles,
  ShieldCheck,
  GitCompare,
  CheckCircle2,
  XCircle,
  AlertCircle,
  ChevronRight,
  ArrowLeft,
  BarChart3,
  FileText,
  Lightbulb,
  BookOpen,
  Plus,
  Minus,
  RefreshCw,
  Database,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { AIBadge } from "@/components/ai-badge";
import {
  getAIAnalysisResult,
  AIAnalysisResult,
  AIDiffHunk,
  AIRecommendation,
  SEED_TRUST_REPORT,
} from "@/lib/db";

// ── Fallback seed data when no analysis has been run ──────────────────────────
function buildFallback(): AIAnalysisResult {
  return {
    trust_score: SEED_TRUST_REPORT.confidence_score,
    structural_integrity: SEED_TRUST_REPORT.structural_integrity,
    semantic_consistency: SEED_TRUST_REPORT.semantic_consistency,
    citation_accuracy: SEED_TRUST_REPORT.citation_accuracy,
    summary:
      "No live AI analysis has been run yet. The data below is from the demo database. " +
      "Upload two manuscript versions on the Upload page to get real Gemini-powered results.",
    diff_hunks: [
      {
        chapter: "Chapter 1 — Introduction",
        original:
          "The study investigates the fundamental properties of quantum entanglement.",
        revised:
          "The study rigorously investigates the fundamental properties of quantum entanglement and decoherence.",
        type: "modification",
        significance: "medium",
        reason: "Scope expanded to include decoherence analysis.",
      },
      {
        chapter: "Chapter 3 — Methodology",
        original: "Data was collected using a qualitative survey instrument.",
        revised:
          "Data was collected using a mixed-methods survey and observational instrument.",
        type: "modification",
        significance: "high",
        reason: "Methodology significantly broadened.",
      },
      {
        chapter: "Chapter 5 — Appendix B",
        original: "",
        revised:
          "Appendix B: Raw experimental data tables for all trials (n=240).",
        type: "addition",
        significance: "medium",
        reason: "New appendix added with raw data.",
      },
    ],
    corrections_matched: [
      {
        correction_text: "Fix typo in 'Quantum Decoherence' (Chapter 4)",
        matched_hunk: "Chapter 1 — Introduction",
        confidence: 0.91,
        status: "applied",
      },
      {
        correction_text: "Add citation for statistical anomaly reference [42]",
        matched_hunk: "none",
        confidence: 0.45,
        status: "missing",
      },
    ],
    recommendations: [
      {
        priority: "High" as const,
        category: "Semantic",
        text: "Upload two manuscript versions and run AI analysis to get real Gemini-powered recommendations.",
      },
      {
        priority: "Medium" as const,
        category: "Structural",
        text: "Review section ordering — the methodology chapter may benefit from clearer subsection delineation.",
      },
      {
        priority: "Medium" as const,
        category: "Citation",
        text: "Verify all reference links are active and correctly formatted (IEEE / APA style).",
      },
      {
        priority: "Low" as const,
        category: "Style",
        text: "Standardize pronoun usage across chapters 2 and 4 for editorial consistency.",
      },
    ],
    powered_by: "heuristic",
  };
}

// ── Sub-components ─────────────────────────────────────────────────────────────

function TrustScoreGauge({ score }: { score: number }) {
  const [displayed, setDisplayed] = useState(0);
  useEffect(() => {
    const timeout = setTimeout(() => {
      let current = 0;
      const step = score / 60;
      const interval = setInterval(() => {
        current = Math.min(current + step, score);
        setDisplayed(Math.round(current));
        if (current >= score) clearInterval(interval);
      }, 16);
      return () => clearInterval(interval);
    }, 300);
    return () => clearTimeout(timeout);
  }, [score]);

  const colour =
    score >= 90
      ? "#10B981"
      : score >= 75
      ? "#06B6D4"
      : score >= 60
      ? "#F59E0B"
      : "#EF4444";

  const circumference = 2 * Math.PI * 54;
  const offset = circumference * (1 - displayed / 100);

  return (
    <div className="flex flex-col items-center gap-2">
      <svg width="140" height="140" viewBox="0 0 140 140">
        <circle
          cx="70"
          cy="70"
          r="54"
          fill="none"
          stroke="hsl(var(--muted))"
          strokeWidth="12"
        />
        <circle
          cx="70"
          cy="70"
          r="54"
          fill="none"
          stroke={colour}
          strokeWidth="12"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          transform="rotate(-90 70 70)"
          style={{ transition: "stroke-dashoffset 0.05s linear" }}
        />
        <text
          x="70"
          y="67"
          textAnchor="middle"
          fill={colour}
          fontSize="28"
          fontWeight="bold"
          fontFamily="inherit"
        >
          {displayed}
        </text>
        <text
          x="70"
          y="84"
          textAnchor="middle"
          fill="hsl(var(--muted-foreground))"
          fontSize="11"
          fontFamily="inherit"
        >
          / 100
        </text>
      </svg>
      <span className="text-sm font-semibold text-foreground">Trust Score</span>
    </div>
  );
}

function MetricBar({
  label,
  value,
  colour,
}: {
  label: string;
  value: number;
  colour: string;
}) {
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between text-sm">
        <span className="text-muted-foreground">{label}</span>
        <span className="font-semibold" style={{ color: colour }}>
          {value.toFixed(1)}%
        </span>
      </div>
      <div className="h-2 bg-muted rounded-full overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${value}%`, backgroundColor: colour }}
        />
      </div>
    </div>
  );
}

function HunkIcon({ type }: { type: AIDiffHunk["type"] }) {
  if (type === "addition")
    return <Plus className="h-4 w-4 text-emerald-400 shrink-0" />;
  if (type === "deletion")
    return <Minus className="h-4 w-4 text-red-400 shrink-0" />;
  if (type === "modification")
    return <RefreshCw className="h-4 w-4 text-amber-400 shrink-0" />;
  return <CheckCircle2 className="h-4 w-4 text-muted-foreground shrink-0" />;
}

const SIGNIFICANCE_COLOUR: Record<AIDiffHunk["significance"], string> = {
  high: "border-red-500/30 bg-red-500/5",
  medium: "border-amber-500/30 bg-amber-500/5",
  low: "border-border bg-card",
};

const PRIORITY_COLOUR: Record<AIRecommendation["priority"], string> = {
  High: "border-red-500/40 bg-red-500/5 text-red-400",
  Medium: "border-amber-400/40 bg-amber-400/5 text-amber-400",
  Low: "border-emerald-500/40 bg-emerald-500/5 text-emerald-400",
};

// ── Page ───────────────────────────────────────────────────────────────────────

export default function AIAnalysisPage() {
  const [result, setResult] = useState<AIAnalysisResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const live = getAIAnalysisResult();
    setResult(live ?? buildFallback());
    setLoading(false);
  }, []);

  if (loading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center h-64">
          <Sparkles className="h-8 w-8 text-primary animate-spin" />
        </div>
      </AppShell>
    );
  }

  const r = result!;
  const isFallback = r.powered_by === "heuristic";

  return (
    <AppShell>
      <div className="max-w-5xl mx-auto space-y-8 animate-fade-in">


        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 animate-slide-up">
          <div>
            <h2 className="text-3xl font-bold text-foreground">
              AI Analysis Results
            </h2>
            <p className="text-muted-foreground mt-1">
              Semantic comparison, trust metrics, and editorial recommendations
            </p>
          </div>
          <div className="flex items-center gap-3 flex-wrap">
            <AIBadge powered_by={r.powered_by} />
            <Link
              href="/upload"
              className="inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors border border-border rounded-lg px-3 py-1.5"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              New Analysis
            </Link>
          </div>
        </div>

        {/* Demo notice */}
        {isFallback && (
          <div className="flex items-start gap-3 bg-amber-500/10 border border-amber-500/30 text-amber-400 rounded-lg p-4 animate-fade-in">
            <Database className="h-5 w-5 mt-0.5 shrink-0" />
            <div>
              <p className="font-semibold text-sm">Demo Database Mode</p>
              <p className="text-sm mt-0.5 opacity-90">{r.summary}</p>
            </div>
          </div>
        )}

        {/* ── Row 1: Trust Score + Metrics ── */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 animate-slide-up stagger-1">
          {/* Gauge card */}
          <div className="bg-card border border-border rounded-2xl p-8 flex flex-col items-center gap-6">
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-primary" />
              <h3 className="font-semibold text-foreground">Trust Score</h3>
            </div>
            <TrustScoreGauge score={r.trust_score} />
          </div>

          {/* Metrics card */}
          <div className="bg-card border border-border rounded-2xl p-6 flex flex-col justify-center gap-5">
            <div className="flex items-center gap-2 mb-1">
              <BarChart3 className="h-5 w-5 text-primary" />
              <h3 className="font-semibold text-foreground">Confidence Breakdown</h3>
            </div>
            <MetricBar
              label="Structural Integrity"
              value={r.structural_integrity}
              colour="#06B6D4"
            />
            <MetricBar
              label="Semantic Consistency"
              value={r.semantic_consistency}
              colour="#8B5CF6"
            />
            <MetricBar
              label="Citation Accuracy"
              value={r.citation_accuracy}
              colour="#10B981"
            />
          </div>
        </div>

        {/* ── AI Summary ── */}
        {!isFallback && (
          <div className="bg-primary/5 border border-primary/20 rounded-2xl p-6 space-y-3 animate-slide-up stagger-2">
            <div className="flex items-center gap-2">
              <BookOpen className="h-5 w-5 text-primary" />
              <h3 className="font-semibold text-primary">AI Editorial Summary</h3>
            </div>
            <p className="text-foreground leading-relaxed">{r.summary}</p>
          </div>
        )}

        {/* ── Semantic Diff ── */}
        <div className="space-y-4 animate-slide-up stagger-2">
          <div className="flex items-center gap-2">
            <GitCompare className="h-5 w-5 text-primary" />
            <h3 className="text-xl font-semibold text-foreground">
              Semantic Diff
            </h3>
            <span className="ml-auto text-xs text-muted-foreground">
              {r.diff_hunks.length} change{r.diff_hunks.length !== 1 ? "s" : ""}{" "}
              detected
            </span>
          </div>

          {r.diff_hunks.map((hunk, i) => (
            <div
              key={i}
              className={cn(
                "rounded-xl border p-5 space-y-3 transition-all",
                SIGNIFICANCE_COLOUR[hunk.significance]
              )}
            >
              <div className="flex items-center gap-2 flex-wrap">
                <HunkIcon type={hunk.type} />
                <span className="text-sm font-semibold text-foreground">
                  {hunk.chapter}
                </span>
                <span
                  className={cn(
                    "ml-auto text-[10px] uppercase tracking-wider px-2 py-0.5 rounded-full font-semibold border",
                    hunk.significance === "high"
                      ? "border-red-500/40 text-red-400 bg-red-500/10"
                      : hunk.significance === "medium"
                      ? "border-amber-400/40 text-amber-400 bg-amber-400/10"
                      : "border-border text-muted-foreground"
                  )}
                >
                  {hunk.significance}
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                {hunk.type !== "addition" && hunk.original && (
                  <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3">
                    <p className="text-[10px] uppercase tracking-wider text-red-400 font-semibold mb-1">
                      Original
                    </p>
                    <p className="text-foreground/80 leading-relaxed">
                      {hunk.original}
                    </p>
                  </div>
                )}
                {hunk.type !== "deletion" && hunk.revised && (
                  <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-lg p-3">
                    <p className="text-[10px] uppercase tracking-wider text-emerald-400 font-semibold mb-1">
                      Revised
                    </p>
                    <p className="text-foreground/80 leading-relaxed">
                      {hunk.revised}
                    </p>
                  </div>
                )}
              </div>

              <p className="text-xs text-muted-foreground italic">
                {hunk.reason}
              </p>
            </div>
          ))}
        </div>

        {/* ── Corrections Matched ── */}
        {r.corrections_matched.length > 0 && (
          <div className="space-y-4 animate-slide-up stagger-3">
            <div className="flex items-center gap-2">
              <FileText className="h-5 w-5 text-primary" />
              <h3 className="text-xl font-semibold text-foreground">
                Corrections Matched
              </h3>
            </div>

            <div className="bg-card border border-border rounded-2xl overflow-hidden">
              <table className="w-full text-sm">
                <thead className="border-b border-border bg-muted/30">
                  <tr>
                    <th className="text-left px-4 py-3 text-muted-foreground font-medium">
                      Errata Item
                    </th>
                    <th className="text-left px-4 py-3 text-muted-foreground font-medium hidden md:table-cell">
                      Matched In
                    </th>
                    <th className="text-left px-4 py-3 text-muted-foreground font-medium">
                      Confidence
                    </th>
                    <th className="text-left px-4 py-3 text-muted-foreground font-medium">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {r.corrections_matched.map((c, i) => (
                    <tr
                      key={i}
                      className="hover:bg-muted/20 transition-colors"
                    >
                      <td className="px-4 py-3 text-foreground">
                        {c.correction_text}
                      </td>
                      <td className="px-4 py-3 text-muted-foreground hidden md:table-cell">
                        {c.matched_hunk === "none" ? "—" : c.matched_hunk}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="h-1.5 w-16 bg-muted rounded-full overflow-hidden">
                            <div
                              className="h-full rounded-full bg-primary"
                              style={{ width: `${c.confidence * 100}%` }}
                            />
                          </div>
                          <span className="text-xs text-muted-foreground">
                            {Math.round(c.confidence * 100)}%
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        {c.status === "applied" ? (
                          <span className="inline-flex items-center gap-1 text-xs text-emerald-400 font-semibold">
                            <CheckCircle2 className="h-3 w-3" /> Applied
                          </span>
                        ) : c.status === "partial" ? (
                          <span className="inline-flex items-center gap-1 text-xs text-amber-400 font-semibold">
                            <AlertCircle className="h-3 w-3" /> Partial
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-xs text-red-400 font-semibold">
                            <XCircle className="h-3 w-3" /> Missing
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ── Recommendations ── */}
        <div className="space-y-4 animate-slide-up stagger-4">
          <div className="flex items-center gap-2">
            <Lightbulb className="h-5 w-5 text-primary" />
            <h3 className="text-xl font-semibold text-foreground">
              AI Recommendations
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {r.recommendations.map((rec, i) => (
              <div
                key={i}
                className={cn(
                  "rounded-xl border p-5 space-y-2 transition-all hover:shadow-md",
                  PRIORITY_COLOUR[rec.priority]
                )}
              >
                <div className="flex items-center gap-2">
                  <span
                    className={cn(
                      "text-[10px] uppercase tracking-wider font-bold px-2 py-0.5 rounded-full border",
                      PRIORITY_COLOUR[rec.priority]
                    )}
                  >
                    {rec.priority}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {rec.category}
                  </span>
                </div>
                <p className="text-sm text-foreground leading-relaxed">
                  {rec.text}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* ── Action buttons ── */}
        <div className="flex flex-wrap gap-3 pb-8 animate-slide-up stagger-4">
          <Link
            href="/trust-report"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-primary-foreground font-semibold text-sm hover:bg-primary/90 transition-colors"
          >
            <ShieldCheck className="h-4 w-4" />
            View Full Trust Report
            <ChevronRight className="h-4 w-4" />
          </Link>
          <Link
            href="/comparison"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg border border-border text-foreground font-semibold text-sm hover:bg-muted/50 transition-colors"
          >
            <GitCompare className="h-4 w-4" />
            Side-by-Side Comparison
          </Link>
          <Link
            href="/upload"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg border border-border text-muted-foreground font-semibold text-sm hover:bg-muted/50 transition-colors"
          >
            <ArrowLeft className="h-4 w-4" />
            New Upload
          </Link>
        </div>
      </div>
    </AppShell>
  );
}
