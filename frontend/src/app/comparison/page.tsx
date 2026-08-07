"use client";

import { useState } from "react";
import Link from "next/link";
import {
  FileText,
  SplitSquareHorizontal,
  AlignJustify,
  Check,
  Search,
  ShieldCheck,
  Database,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { SEED_DOCUMENT_VERSIONS, SEED_RECOMMENDATION } from "@/lib/db";

type DiffType = "added" | "removed" | "modified" | "relocated" | null;

type DiffSegment = {
  text: string;
  type: DiffType;
};

type Paragraph = DiffSegment[];

const CANDIDATE_A: Paragraph[] = [
  [
    {
      text: "The implementation of large language models within security operations centers requires careful consideration of data governance policies.",
      type: null,
    },
  ],
  [
    { text: "Our analysis indicates that ", type: null },
    { text: "Candidate A (v4 Final)", type: null },
    {
      text: " provides a more stable baseline for automated threat detection compared to legacy systems.",
      type: "modified",
    },
  ],
  [
    { text: "Specifically, the integration of ", type: null },
    { text: "real-time vector embeddings", type: "added" },
    {
      text: " allows for rapid contextual correlation across diverse log sources.",
      type: null,
    },
  ],
  [
    { text: "However, the deployment must be phased to ensure ", type: null },
    { text: "compliance with regional data sovereignty mandates", type: "relocated" },
    { text: ".", type: null },
  ],
  [
    {
      text: "Initial testing showed a reduction in false positives by 42% when the model was fine-tuned on organization-specific incident reports.",
      type: null,
    },
  ],
];

const CANDIDATE_B: Paragraph[] = [
  [
    {
      text: "The implementation of large language models within security operations centers requires careful consideration of data governance policies.",
      type: null,
    },
  ],
  [
    { text: "Our analysis indicates that Candidate B (v3 AI Correction) provides a ", type: null },
    { text: "revolutionary approach to", type: "removed" },
    {
      text: " baseline automated threat detection compared to legacy systems.",
      type: "modified",
    },
  ],
  [
    { text: "Specifically, the integration of ", type: null },
    { text: "standard API queries", type: "removed" },
    {
      text: " allows for rapid contextual correlation across diverse log sources.",
      type: null,
    },
  ],
  [
    { text: "Compliance with regional data sovereignty mandates", type: "relocated" },
    { text: " must dictate the phased deployment schedule.", type: null },
  ],
  [
    { text: "Initial testing showed a reduction in false positives by ", type: null },
    { text: "approximately 30%", type: "modified" },
    {
      text: " when the model was fine-tuned on organization-specific incident reports.",
      type: null,
    },
  ],
];

const DIFF_STYLES: Record<Exclude<DiffType, null>, string> = {
  added: "bg-[#22C55E]/15 text-[#4ADE80] border-b border-dashed border-[#22C55E]",
  removed: "bg-[#EF4444]/10 text-[#F87171] line-through",
  modified: "border-b-2 border-[#F59E0B] text-[#FBBF24]",
  relocated: "text-[#C084FC] border-l-2 border-[#8B5CF6] bg-[#8B5CF6]/10 pl-1",
};

const LEGEND: { label: string; type: Exclude<DiffType, null> }[] = [
  { label: "Added", type: "added" },
  { label: "Removed", type: "removed" },
  { label: "Modified", type: "modified" },
  { label: "Relocated", type: "relocated" },
];

function renderParagraph(paragraph: Paragraph, key: number) {
  return (
    <p key={key}>
      {paragraph.map((segment, i) =>
        segment.type ? (
          <span key={i} className={cn(DIFF_STYLES[segment.type])}>
            {segment.text}
          </span>
        ) : (
          <span key={i}>{segment.text}</span>
        )
      )}
    </p>
  );
}

export default function ComparisonPage() {
  const [view, setView] = useState<"split" | "inline">("split");
  const [accepted, setAccepted] = useState<"A" | "B" | null>("A");

  const verA = SEED_DOCUMENT_VERSIONS.find((v) => v.id === "ver-104-uuid") || SEED_DOCUMENT_VERSIONS[3];
  const verB = SEED_DOCUMENT_VERSIONS.find((v) => v.id === "ver-103-uuid") || SEED_DOCUMENT_VERSIONS[2];

  return (
    <AppShell>
      <div className="flex flex-col gap-6 animate-fade-in max-w-[1600px] mx-auto">


        {/* Header + view toggle */}
        <div className="flex justify-between items-end flex-wrap gap-4 animate-slide-up">
          <div>
            <div className="flex items-center gap-2 text-primary text-xs font-semibold uppercase tracking-wider mb-1">
              <Database className="h-4 w-4" /> PostgreSQL Table: <code className="font-mono bg-muted px-1.5 py-0.5 rounded">final_comparison</code> &amp; <code className="font-mono bg-muted px-1.5 py-0.5 rounded">recommendations</code>
            </div>
            <h1 className="text-4xl font-bold text-foreground">
              Compare Manuscript Candidates
            </h1>
            <p className="text-muted-foreground mt-1">
              Evaluating diff matrix between SQL Document Version A (<code className="font-mono text-primary">{verA.label}</code>) and Version B (<code className="font-mono text-primary">{verB.label}</code>).
            </p>
          </div>

          <div className="flex bg-card border border-border rounded-lg p-1">
            <button
              onClick={() => setView("split")}
              className={cn(
                "px-4 py-2 text-sm font-semibold rounded-md flex items-center gap-2 transition-colors",
                view === "split"
                  ? "bg-primary text-primary-foreground shadow-sm"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <SplitSquareHorizontal className="h-4 w-4" />
              Side-by-side
            </button>
            <button
              onClick={() => setView("inline")}
              className={cn(
                "px-4 py-2 text-sm font-semibold rounded-md flex items-center gap-2 transition-colors",
                view === "inline"
                  ? "bg-primary text-primary-foreground shadow-sm"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <AlignJustify className="h-4 w-4" />
              Inline
            </button>
          </div>
        </div>

        {/* Recommendation banner */}
        <div className="relative rounded-xl p-4 flex items-center justify-between border border-border/50 overflow-hidden group animate-slide-up stagger-1 shadow-lg">
          <div className="absolute inset-0 bg-gradient-to-r from-[#8B5CF6]/20 to-primary/20 z-0 animate-pulse-glow" />
          <div className="absolute inset-0 bg-card/80 backdrop-blur-sm z-0 group-hover:bg-card/60 transition-colors duration-500" />

          <div className="relative z-10 flex items-center gap-4">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-[#8B5CF6] to-primary flex items-center justify-center shrink-0">
              <Check className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-foreground flex items-center gap-2 flex-wrap">
                {accepted ? `Accepted: Candidate ${accepted} (${accepted === "A" ? verA.label : verB.label})` : "Recommended: Candidate A"}
                <span className="bg-[#22C55E]/20 text-[#4ADE80] border border-[#22C55E]/30 px-2 py-0.5 rounded text-xs font-mono">
                  {Math.round(SEED_RECOMMENDATION.confidence * 100)}% SQL Recommendation Confidence
                </span>
              </h3>
              <p className="text-sm text-muted-foreground mt-1">
                Candidate A ({verA.sublabel}) preserves essential semantic structures with zero unverified assertions.
              </p>
            </div>
          </div>

          <div className="relative z-10 flex items-center gap-3 flex-wrap shrink-0">
            <button
              onClick={() => setAccepted("A")}
              disabled={accepted === "A"}
              className="px-6 h-12 bg-white text-primary font-bold rounded-lg hover:bg-blue-50 transition-colors disabled:opacity-70 disabled:cursor-default"
            >
              {accepted === "A" ? "✓ Candidate A Accepted" : "Accept Candidate A"}
            </button>
            {accepted && (
              <Link
                href="/trust-report"
                className="px-6 h-12 bg-primary text-primary-foreground font-bold rounded-lg hover:bg-primary/90 transition-colors flex items-center gap-2"
              >
                <ShieldCheck className="h-4 w-4" />
                View Trust Report
              </Link>
            )}
          </div>
        </div>

        {/* Legend */}
        <div className="bg-card/90 backdrop-blur-xl border border-border rounded-lg p-3 flex flex-wrap items-center gap-6">
          <span className="text-sm font-semibold text-muted-foreground uppercase tracking-wider">
            Legend:
          </span>
          {LEGEND.map(({ label, type }) => (
            <div key={type} className="flex items-center gap-2">
              <div className={cn("w-4 h-4 rounded-sm", DIFF_STYLES[type])} />
              <span className="text-sm">{label}</span>
            </div>
          ))}
        </div>

        {/* Diff panels */}
        <div
          className={cn(
            "grid gap-4 flex-1 min-h-[600px]",
            view === "split" ? "grid-cols-1 lg:grid-cols-2" : "grid-cols-1"
          )}
        >
          {/* Candidate A */}
          <div
            className={cn(
              "bg-card/90 backdrop-blur-xl border rounded-2xl flex flex-col overflow-hidden shadow-lg animate-slide-up stagger-2 transition-all duration-300 hover:border-primary/50",
              accepted === "A" ? "border-accent shadow-[0_0_25px_rgba(6,182,212,0.2)]" : "border-border"
            )}
          >
            <div className="p-4 border-b border-border flex justify-between items-center bg-card/50">
              <div className="flex items-center gap-3">
                <FileText className="h-5 w-5 text-primary" />
                <div>
                  <h2 className="text-lg font-bold text-foreground">Candidate A ({verA.label})</h2>
                  <p className="text-xs font-mono text-muted-foreground">UUID: {verA.id}</p>
                </div>
              </div>
              <div className="bg-[#22C55E]/10 border border-[#22C55E]/20 px-3 py-1 rounded-full flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#22C55E]" />
                <span className="font-mono text-xs text-[#4ADE80]">
                  98% Integrity Match
                </span>
              </div>
            </div>
            <div className="p-6 overflow-y-auto flex-1 font-mono text-sm leading-relaxed text-foreground/90 space-y-4">
              {CANDIDATE_A.map(renderParagraph)}
            </div>
            <div className="p-4 border-t border-border bg-card/30 flex justify-end">
              <button
                onClick={() => setAccepted("A")}
                disabled={accepted === "A"}
                className="px-5 h-10 bg-card border border-border text-foreground text-sm font-bold rounded-lg hover:bg-muted hover:border-primary transition-colors disabled:opacity-70 disabled:cursor-default"
              >
                {accepted === "A" ? "✓ Candidate A Accepted" : "Accept Candidate A"}
              </button>
            </div>
          </div>

          {/* Candidate B */}
          <div
            className={cn(
              "bg-card/90 backdrop-blur-xl border rounded-2xl flex flex-col overflow-hidden shadow-lg animate-slide-up stagger-3 transition-all duration-300 hover:border-primary/50",
              accepted === "B" ? "border-accent shadow-[0_0_25px_rgba(6,182,212,0.2)]" : "border-border"
            )}
          >
            <div className="p-4 border-b border-border flex justify-between items-center bg-card/50">
              <div className="flex items-center gap-3">
                <FileText className="h-5 w-5 text-secondary-foreground" />
                <div>
                  <h2 className="text-lg font-bold text-foreground">Candidate B ({verB.label})</h2>
                  <p className="text-xs font-mono text-muted-foreground">UUID: {verB.id}</p>
                </div>
              </div>
              <div className="bg-[#F59E0B]/10 border border-[#F59E0B]/20 px-3 py-1 rounded-full flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#F59E0B]" />
                <span className="font-mono text-xs text-[#FBBF24]">
                  84% Integrity Match
                </span>
              </div>
            </div>
            <div className="p-6 overflow-y-auto flex-1 font-mono text-sm leading-relaxed text-foreground/90 space-y-4">
              {CANDIDATE_B.map(renderParagraph)}
            </div>
            <div className="p-4 border-t border-border bg-card/30 flex justify-end">
              <button
                onClick={() => setAccepted("B")}
                disabled={accepted === "B"}
                className="px-5 h-10 bg-card border border-border text-foreground text-sm font-bold rounded-lg hover:bg-muted hover:border-primary transition-colors disabled:opacity-70 disabled:cursor-default"
              >
                {accepted === "B" ? "✓ Candidate B Accepted" : "Accept Candidate B"}
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}