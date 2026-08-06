"use client";

import { useState } from "react";
import {
  FileDown,
  Sparkles,
  BarChart3,
  AlertTriangle,
  AlertCircle,
  Users,
  ShieldCheck,
  ChevronDown,
  CheckCircle2,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";

type ConfidenceMetric = {
  label: string;
  value: number;
  barClassName: string;
  textClassName: string;
};

const CONFIDENCE_METRICS: ConfidenceMetric[] = [
  {
    label: "Structural Integrity",
    value: 99,
    barClassName: "bg-secondary",
    textClassName: "text-secondary",
  },
  {
    label: "Semantic Consistency",
    value: 97,
    barClassName: "bg-primary",
    textClassName: "text-primary",
  },
  {
    label: "Citation Accuracy",
    value: 98,
    barClassName: "bg-[#10B981]",
    textClassName: "text-[#10B981]",
  },
];

const MISSING_FIXES = [
  {
    chapter: "Chapter 4",
    detail: "Minor typo in technical term 'Quantum Decoherence'",
  },
  {
    chapter: "Chapter 9",
    detail: "Missing citation link for ref [42] regarding statistical anomalies.",
  },
];

type ReviewItem = {
  id: string;
  ticket: string;
  description: string;
  initials: string;
};

const REVIEW_QUEUE: ReviewItem[] = [
  { id: "402", ticket: "#402", description: "Sentence structure ambiguity", initials: "SM" },
  { id: "415", ticket: "#415", description: "Potential tone shift in conclusion", initials: "AK" },
];

const EVIDENCE = [
  {
    id: "e1",
    title: "Citation: Chapter 2, p. 42",
    body: "quote" as const,
    content:
      "The data definitively shows a correlation between the two variables under study.",
  },
  {
    id: "e2",
    title: "Verification: Cross-referenced with Manuscript V2.1",
    body: "check" as const,
    content: "Structure maintained intact.",
  },
];

export default function TrustReportPage() {
  const [reviewed, setReviewed] = useState<Record<string, boolean>>({});
  const [exporting, setExporting] = useState(false);

  const toggleReviewed = (id: string) => {
    setReviewed((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const reviewedCount = Object.values(reviewed).filter(Boolean).length;

  const handleExport = () => {
    setExporting(true);
    setTimeout(() => setExporting(false), 1500);
  };

  // Circular progress ring math (r=50, circumference ≈ 314)
  const circumference = 2 * Math.PI * 50;
  const confidence = 98;
  const dashOffset = circumference * (1 - confidence / 100);

  return (
    <AppShell>
      <div className="space-y-8 max-w-6xl mx-auto pb-8">
        {/* Header */}
        <div className="flex justify-between items-center flex-wrap gap-4">
          <h2 className="text-3xl font-bold text-foreground">Trust Report</h2>
          <button
            onClick={handleExport}
            disabled={exporting}
            className="bg-primary hover:bg-primary/90 text-primary-foreground text-sm font-semibold px-6 h-12 rounded-[10px] transition-colors flex items-center gap-2 disabled:opacity-60"
          >
            <FileDown className="h-4 w-4" />
            {exporting ? "Exporting..." : "Export PDF"}
          </button>
        </div>

        {/* Hero recommendation card */}
        <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6 flex flex-col md:flex-row items-center justify-between gap-8 relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-r from-primary/10 to-secondary/10 pointer-events-none" />

          <div className="flex-1 relative z-10">
            <div className="flex items-center gap-3 mb-4">
              <Sparkles className="h-6 w-6 text-secondary" />
              <h3 className="text-xl font-bold text-foreground">
                Recommendation: Version 4 (Final Correction)
              </h3>
            </div>
            <p className="text-muted-foreground max-w-2xl">
              Analysis confirms high semantic alignment and structural integrity
              across all 12 chapters. Recommended for final publication review.
            </p>
          </div>

          <div className="flex flex-col items-center justify-center relative z-10 shrink-0">
            <div className="relative w-32 h-32 flex items-center justify-center">
              <svg className="w-full h-full -rotate-90" viewBox="0 0 120 120">
                <defs>
                  <linearGradient id="gradientRing" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#8B5CF6" />
                    <stop offset="100%" stopColor="#06B6D4" />
                  </linearGradient>
                </defs>
                <circle
                  cx="60"
                  cy="60"
                  r="50"
                  fill="transparent"
                  stroke="#1E293B"
                  strokeWidth="8"
                />
                <circle
                  cx="60"
                  cy="60"
                  r="50"
                  fill="transparent"
                  stroke="url(#gradientRing)"
                  strokeWidth="8"
                  strokeLinecap="round"
                  strokeDasharray={circumference}
                  strokeDashoffset={dashOffset}
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-3xl font-bold text-foreground">
                  {confidence}
                  <span className="text-xl">%</span>
                </span>
              </div>
            </div>
            <span className="text-xs text-muted-foreground mt-2 uppercase tracking-wide">
              Confidence
            </span>
          </div>
        </div>

        {/* Bento grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {/* Confidence breakdown */}
          <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6 flex flex-col">
            <h4 className="text-lg font-semibold text-foreground mb-6 flex items-center gap-2">
              <BarChart3 className="h-5 w-5 text-muted-foreground" />
              Confidence Breakdown
            </h4>
            <div className="space-y-6 flex-1 justify-center flex flex-col">
              {CONFIDENCE_METRICS.map((metric) => (
                <div key={metric.label}>
                  <div className="flex justify-between text-xs font-semibold mb-2">
                    <span className="text-foreground/80">{metric.label}</span>
                    <span className={cn("font-mono", metric.textClassName)}>
                      {metric.value}%
                    </span>
                  </div>
                  <div className="w-full bg-muted rounded-full h-2">
                    <div
                      className={cn("h-2 rounded-full", metric.barClassName)}
                      style={{ width: `${metric.value}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Missing fixes */}
          <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6">
            <h4 className="text-lg font-semibold text-foreground mb-6 flex items-center gap-2">
              <AlertTriangle className="h-5 w-5 text-[#F59E0B]" />
              Missing Fixes
            </h4>
            <ul className="space-y-4">
              {MISSING_FIXES.map((fix) => (
                <li
                  key={fix.chapter}
                  className="flex items-start gap-3 p-3 rounded-lg bg-muted/50 border border-border"
                >
                  <AlertCircle className="h-4 w-4 text-[#F59E0B] mt-0.5 shrink-0" />
                  <div>
                    <p className="text-xs font-semibold text-foreground mb-1">
                      {fix.chapter}
                    </p>
                    <p className="text-sm text-muted-foreground">{fix.detail}</p>
                  </div>
                </li>
              ))}
            </ul>
          </div>

          {/* Human review queue */}
          <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6">
            <div className="flex items-center justify-between mb-6">
              <h4 className="text-lg font-semibold text-foreground flex items-center gap-2">
                <Users className="h-5 w-5 text-primary" />
                Human Review Queue
              </h4>
              {reviewedCount > 0 && (
                <span className="text-xs font-mono text-muted-foreground">
                  {reviewedCount}/{REVIEW_QUEUE.length} reviewed
                </span>
              )}
            </div>
            <ul className="space-y-3">
              {REVIEW_QUEUE.map((item) => (
                <li
                  key={item.id}
                  className="flex items-center gap-4 p-3 hover:bg-muted/30 rounded-lg border border-transparent hover:border-border transition-colors"
                >
                  <input
                    type="checkbox"
                    checked={!!reviewed[item.id]}
                    onChange={() => toggleReviewed(item.id)}
                    className="w-5 h-5 rounded border-border bg-background text-primary focus:ring-primary shrink-0"
                  />
                  <div className="w-8 h-8 rounded-full border-2 border-background bg-muted flex items-center justify-center text-[10px] font-semibold text-muted-foreground shrink-0">
                    {item.initials}
                  </div>
                  <div className="flex-1">
                    <p
                      className={cn(
                        "text-sm text-foreground",
                        reviewed[item.id] && "line-through text-muted-foreground"
                      )}
                    >
                      <span className="font-mono text-primary">{item.ticket}</span>{" "}
                      - {item.description}
                    </p>
                  </div>
                </li>
              ))}
            </ul>
          </div>

          {/* Evidence */}
          <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6">
            <h4 className="text-lg font-semibold text-foreground mb-6 flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-[#10B981]" />
              Evidence
            </h4>
            <div className="space-y-4">
              {EVIDENCE.map((item) => (
                <details
                  key={item.id}
                  className="group bg-muted/40 rounded-lg border border-border overflow-hidden"
                >
                  <summary className="flex justify-between items-center text-sm font-semibold p-4 cursor-pointer text-foreground hover:bg-muted/60 list-none">
                    {item.title}
                    <ChevronDown className="h-4 w-4 transition-transform group-open:rotate-180" />
                  </summary>
                  <div className="p-4 border-t border-border bg-card/50">
                    {item.body === "quote" ? (
                      <p className="text-sm text-muted-foreground italic border-l-2 border-[#10B981] pl-3 py-1">
                        &ldquo;{item.content}&rdquo;
                      </p>
                    ) : (
                      <p className="text-sm text-muted-foreground flex items-center gap-2">
                        <CheckCircle2 className="h-4 w-4 text-[#10B981]" />
                        {item.content}
                      </p>
                    )}
                  </div>
                </details>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}