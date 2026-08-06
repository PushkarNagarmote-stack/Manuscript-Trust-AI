"use client";

import { useState } from "react";
import {
  FileText,
  SplitSquareHorizontal,
  AlignJustify,
  Check,
  Search,
  ArrowRightLeft,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";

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
    { text: "Candidate A", type: null },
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
    { text: "Our analysis indicates that Candidate B provides a ", type: null },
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
  const [accepted, setAccepted] = useState<"A" | "B" | null>(null);

  return (
    <AppShell>
      <div className="flex flex-col gap-6">
        {/* Header + view toggle */}
        <div className="flex justify-between items-end flex-wrap gap-4">
          <div>
            <h1 className="text-4xl font-bold text-foreground">
              Compare Candidates
            </h1>
            <p className="text-muted-foreground mt-1">
              Analyzing structural and semantic deviations between AI outputs.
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
        <div className="relative rounded-xl p-4 flex items-center justify-between border border-border/50 overflow-hidden group">
          <div className="absolute inset-0 bg-gradient-to-r from-[#8B5CF6]/20 to-primary/20 z-0" />
          <div className="absolute inset-0 bg-card/80 backdrop-blur-sm z-0 group-hover:bg-card/60 transition-colors duration-500" />

          <div className="relative z-10 flex items-center gap-4">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-[#8B5CF6] to-primary flex items-center justify-center shrink-0">
              <Check className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-foreground flex items-center gap-2 flex-wrap">
                {accepted ? `Accepted: Candidate ${accepted}` : "Recommended: Candidate A"}
                <span className="bg-[#22C55E]/20 text-[#4ADE80] border border-[#22C55E]/30 px-2 py-0.5 rounded text-xs font-mono">
                  96% Match Confidence
                </span>
              </h3>
              <p className="text-sm text-muted-foreground mt-1">
                Candidate A preserves essential semantic structures with fewer
                hallucinated assertions.
              </p>
            </div>
          </div>

          <button
            onClick={() => setAccepted("A")}
            disabled={accepted === "A"}
            className="relative z-10 px-6 h-12 bg-white text-primary font-bold rounded-lg hover:bg-blue-50 transition-colors shrink-0 disabled:opacity-70 disabled:cursor-default"
          >
            {accepted === "A" ? "Candidate A Accepted" : "Accept Candidate A"}
          </button>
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
              "bg-card/90 backdrop-blur-xl border rounded-2xl flex flex-col overflow-hidden shadow-lg",
              accepted === "A" ? "border-accent" : "border-border"
            )}
          >
            <div className="p-4 border-b border-border flex justify-between items-center bg-card/50">
              <div className="flex items-center gap-3">
                <FileText className="h-5 w-5 text-primary" />
                <h2 className="text-lg font-bold text-foreground">Candidate A</h2>
              </div>
              <div className="bg-[#22C55E]/10 border border-[#22C55E]/20 px-3 py-1 rounded-full flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#22C55E]" />
                <span className="font-mono text-xs text-[#4ADE80]">
                  92% Confidence
                </span>
              </div>
            </div>
            <div className="p-6 overflow-y-auto flex-1 font-mono text-sm leading-relaxed text-foreground/90 space-y-4">
              {CANDIDATE_A.map(renderParagraph)}
            </div>
          </div>

          {/* Candidate B */}
          <div
            className={cn(
              "bg-card/90 backdrop-blur-xl border rounded-2xl flex flex-col overflow-hidden shadow-lg",
              accepted === "B" ? "border-accent" : "border-border"
            )}
          >
            <div className="p-4 border-b border-border flex justify-between items-center bg-card/50">
              <div className="flex items-center gap-3">
                <FileText className="h-5 w-5 text-secondary-foreground" />
                <h2 className="text-lg font-bold text-foreground">Candidate B</h2>
              </div>
              <div className="bg-[#F59E0B]/10 border border-[#F59E0B]/20 px-3 py-1 rounded-full flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#F59E0B]" />
                <span className="font-mono text-xs text-[#FBBF24]">
                  84% Confidence
                </span>
              </div>
            </div>
            <div className="p-6 overflow-y-auto flex-1 font-mono text-sm leading-relaxed text-foreground/90 space-y-4">
              {CANDIDATE_B.map(renderParagraph)}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}