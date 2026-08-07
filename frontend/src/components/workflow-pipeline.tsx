"use client";

import Link from "next/link";
import {
  UploadCloud,
  FileCode2,
  SlidersHorizontal,
  GitCompare,
  History,
  Sparkles,
  ShieldCheck,
  CheckCircle2,
  Zap,
  Eye,
  Users,
  Clock,
  Lock,
  TrendingUp,
} from "lucide-react";
import { cn } from "@/lib/utils";

export type WorkflowStepId = 1 | 2 | 3 | 4 | 5 | 6 | 7;

export interface WorkflowPipelineProps {
  currentStep?: WorkflowStepId;
  interactive?: boolean;
  analyzing?: boolean;  // if true, step 4 (AI Comparison) glows/pulses
}

export const WORKFLOW_STEPS = [
  {
    step: 1,
    title: "UPLOAD DOCUMENTS",
    desc: "User submits PDF, DOCX, EPUB, or text files for analysis.",
    icon: UploadCloud,
    href: "/upload",
    formats: ["PDF", "DOCX", "TXT"],
  },
  {
    step: 2,
    title: "PARSING",
    desc: "AI extracts text, metadata, and structure from documents.",
    icon: FileCode2,
    href: "/upload",
    codeTag: "</>",
  },
  {
    step: 3,
    title: "NORMALIZATION",
    desc: "Standardizes formatting and layout across versions.",
    icon: SlidersHorizontal,
    href: "/upload",
    codeTag: "≡",
  },
  {
    step: 4,
    title: "AI COMPARISON",
    desc: "Semantic diff engine detects meaningful changes.",
    icon: GitCompare,
    href: "/ai-analysis",
    codeTag: "A ↔ B",
  },
  {
    step: 5,
    title: "CORRECTION TRACKING",
    desc: "Logs all edits with timestamps and authors.",
    icon: History,
    href: "/timeline",
    codeTag: "⏱",
  },
  {
    step: 6,
    title: "RECOMMENDATION",
    desc: "AI suggests fixes and flags critical inconsistencies.",
    icon: Sparkles,
    href: "/trust-report",
    codeTag: "🪄",
  },
  {
    step: 7,
    title: "TRUST REPORT",
    desc: "Generates scored integrity report with full audit trail.",
    icon: ShieldCheck,
    href: "/trust-report",
    codeTag: "📊",
  },
];

export const WORKFLOW_PILLARS = [
  {
    title: "ACCURATE",
    desc: "Up to 95% accuracy in detecting real changes",
    icon: Zap,
  },
  {
    title: "TRANSPARENT",
    desc: "Complete visibility and version traceability",
    icon: Eye,
  },
  {
    title: "COLLABORATIVE",
    desc: "Better teamwork across editorial roles",
    icon: Users,
  },
  {
    title: "EFFICIENT",
    desc: "60–70% faster review process",
    icon: Clock,
  },
  {
    title: "SECURE",
    desc: "Enterprise-grade security and data protection",
    icon: Lock,
  },
  {
    title: "SCALABLE",
    desc: "Built to handle large documents & teams",
    icon: TrendingUp,
  },
];

export function WorkflowPipeline({ currentStep, interactive = true, analyzing = false }: WorkflowPipelineProps) {
  return (
    <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6 sm:p-8 space-y-8 shadow-2xl animate-slide-up">
      {/* Pipeline Header */}
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 border border-primary/20 text-primary text-xs font-semibold uppercase tracking-widest">
          <Sparkles className="h-3.5 w-3.5" /> IMPACTX Editorial Engine
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-foreground tracking-tight">
          EDITORIAL WORKFLOW PIPELINE
        </h2>
        <p className="text-sm text-muted-foreground max-w-2xl mx-auto">
          AI-Powered Editorial Correction Detection &amp; Reconciliation Workflow
        </p>
      </div>

      {/* 7-Step Horizontally Stepped Flow */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-7 gap-3 relative">
        {WORKFLOW_STEPS.map((item) => {
          const Icon = item.icon;
          const isActive = currentStep === item.step;
          const isPassed = currentStep ? currentStep > item.step : false;

          const content = (
            <div
              className={cn(
                "h-full p-4 rounded-xl border flex flex-col justify-between transition-all duration-300 relative group",
                isActive
                  ? "bg-primary/10 border-primary shadow-[0_0_20px_rgba(37,99,235,0.3)] scale-[1.02]"
                  : isPassed
                  ? "bg-accent/5 border-accent/30 text-foreground/80"
                  : "bg-muted/40 border-border hover:border-primary/50 hover:bg-muted/70",
                analyzing && item.step === 4 && "animate-pulse border-primary shadow-[0_0_30px_rgba(37,99,235,0.5)]"
              )}
            >
              {/* Step Badge */}
              <div className="flex items-center justify-between mb-3">
                <span
                  className={cn(
                    "w-7 h-7 rounded-full flex items-center justify-center font-mono text-xs font-bold border",
                    isActive
                      ? "bg-primary text-primary-foreground border-primary"
                      : isPassed
                      ? "bg-accent text-accent-foreground border-accent"
                      : "bg-muted text-muted-foreground border-border"
                  )}
                >
                  0{item.step}
                </span>
                {isPassed && <CheckCircle2 className="h-4 w-4 text-accent" />}
              </div>

              {/* Icon & Title */}
              <div className="space-y-2 mb-3">
                <div className="w-10 h-10 rounded-lg bg-card border border-border flex items-center justify-center text-primary group-hover:scale-110 transition-transform">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-xs font-bold text-foreground tracking-wider uppercase leading-tight">
                  {item.title}
                </h3>
                <p className="text-[11px] text-muted-foreground leading-snug line-clamp-3">
                  {item.desc}
                </p>
              </div>

              {/* Tag at bottom */}
              <div className="pt-2 border-t border-border/50 flex items-center justify-between text-[10px] font-mono text-muted-foreground">
                {item.formats ? (
                  <div className="flex gap-1">
                    {item.formats.map((f) => (
                      <span key={f} className="px-1.5 py-0.5 rounded bg-muted text-foreground">
                        {f}
                      </span>
                    ))}
                  </div>
                ) : (
                  <span className="px-2 py-0.5 rounded bg-muted text-primary font-bold">
                    {item.codeTag}
                  </span>
                )}
              </div>
            </div>
          );

          return interactive ? (
            <Link key={item.step} href={item.href} className="block h-full">
              {content}
            </Link>
          ) : (
            <div key={item.step} className="h-full">
              {content}
            </div>
          );
        })}
      </div>

      {/* Bottom Pillars */}
      <div className="pt-4 border-t border-border grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 text-center">
        {WORKFLOW_PILLARS.map((p) => {
          const PillarIcon = p.icon;
          return (
            <div
              key={p.title}
              className="p-3 rounded-lg bg-muted/30 border border-border/60 flex flex-col items-center justify-center space-y-1.5 hover:border-primary/40 transition-colors"
            >
              <PillarIcon className="h-4 w-4 text-primary" />
              <div className="text-[11px] font-bold text-foreground uppercase tracking-wider">
                {p.title}
              </div>
              <div className="text-[10px] text-muted-foreground leading-tight">
                {p.desc}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
