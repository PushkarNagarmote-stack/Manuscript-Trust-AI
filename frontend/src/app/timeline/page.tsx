"use client";

import { useState } from "react";
import {
  Minus,
  Plus,
  Maximize,
  CheckCircle2,
  Info,
  Undo2,
  HelpCircle,
  XCircle,
  ListChecks,
  Search,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";

type CorrectionStatus = "applied" | "retained" | "reverted" | "uncertain";

type Correction = {
  id: string;
  description: string;
  status: CorrectionStatus;
};

type VersionNode = {
  id: string;
  label: string;
  sublabel: string;
  pending?: boolean;
  stats: { applied: number; retained: number; reverted: number; uncertain: number };
  corrections: Correction[];
};

const STATUS_CONFIG: Record<
  CorrectionStatus,
  { label: string; icon: typeof CheckCircle2; className: string; dotClassName: string }
> = {
  applied: {
    label: "Applied",
    icon: CheckCircle2,
    className: "bg-[#22C55E]/10 text-[#22C55E] border-[#22C55E]/20",
    dotClassName: "bg-[#22C55E]/10 border-[#22C55E]/30 text-[#22C55E]",
  },
  retained: {
    label: "Retained",
    icon: Info,
    className: "bg-[#3B82F6]/10 text-[#3B82F6] border-[#3B82F6]/20",
    dotClassName: "bg-[#3B82F6]/10 border-[#3B82F6]/30 text-[#3B82F6]",
  },
  reverted: {
    label: "Reverted",
    icon: Undo2,
    className: "bg-[#EF4444]/10 text-[#EF4444] border-[#EF4444]/20",
    dotClassName: "bg-[#EF4444]/10 border-[#EF4444]/30 text-[#EF4444]",
  },
  uncertain: {
    label: "Uncertain",
    icon: HelpCircle,
    className: "bg-[#F59E0B]/10 text-[#F59E0B] border-[#F59E0B]/20",
    dotClassName: "bg-[#F59E0B]/10 border-[#F59E0B]/30 text-[#F59E0B]",
  },
};

const VERSIONS: VersionNode[] = [
  {
    id: "v1",
    label: "v1",
    sublabel: "Initial Draft",
    stats: { applied: 0, retained: 0, reverted: 0, uncertain: 0 },
    corrections: [],
  },
  {
    id: "v2",
    label: "v2",
    sublabel: "AI Scan",
    stats: { applied: 6, retained: 20, reverted: 2, uncertain: 1 },
    corrections: [
      { id: "c1", description: "Flagged inconsistent date formatting", status: "applied" },
      { id: "c2", description: "Detected duplicate paragraph in section 3", status: "applied" },
      { id: "c3", description: "Ambiguous pronoun reference on page 2", status: "uncertain" },
    ],
  },
  {
    id: "v3",
    label: "v3",
    sublabel: "AI Correction",
    stats: { applied: 12, retained: 18, reverted: 8, uncertain: 4 },
    corrections: [
      { id: "c4", description: "Spelling correction on page 4", status: "applied" },
      { id: "c5", description: "Structural reorganization of Chapter 2", status: "retained" },
      { id: "c6", description: "Reversion of technical term 'X-102' to 'X-101'", status: "reverted" },
      { id: "c7", description: "Sentence clarity improvement in intro", status: "uncertain" },
    ],
  },
  {
    id: "v4",
    label: "v4",
    sublabel: "Manual Edits",
    stats: { applied: 9, retained: 15, reverted: 1, uncertain: 0 },
    corrections: [
      { id: "c8", description: "Author revised closing argument", status: "applied" },
      { id: "c9", description: "Kept original footnote formatting", status: "retained" },
    ],
  },
  {
    id: "v5",
    label: "v5",
    sublabel: "Final Review",
    pending: true,
    stats: { applied: 0, retained: 0, reverted: 0, uncertain: 0 },
    corrections: [],
  },
];

const LEGEND: { label: string; icon: typeof CheckCircle2; className: string }[] = [
  { label: "Applied", icon: CheckCircle2, className: "text-[#22C55E]" },
  { label: "Retained", icon: Info, className: "text-[#3B82F6]" },
  { label: "Reverted", icon: Undo2, className: "text-[#EF4444]" },
  { label: "Uncertain", icon: HelpCircle, className: "text-[#F59E0B]" },
  { label: "Not Found", icon: XCircle, className: "text-muted-foreground" },
];

const ZOOM_STEP = 0.25;
const MIN_ZOOM = 1;
const MAX_ZOOM = 2.5;

export default function TimelinePage() {
  const [selectedId, setSelectedId] = useState<string>("v3");
  const [zoom, setZoom] = useState(1);

  const selected = VERSIONS.find((v) => v.id === selectedId) ?? VERSIONS[0];

  return (
    <AppShell>
      <div className="flex flex-col gap-8">
        <div>
          <h2 className="text-3xl font-semibold text-foreground">
            Version Timeline
          </h2>
          <p className="text-muted-foreground mt-2">
            Document evolution and AI version control.
          </p>
        </div>

        {/* Timeline canvas */}
        <section className="bg-card/90 backdrop-blur-xl border border-border rounded-xl p-6 relative flex flex-col min-h-[400px]">
          {/* Zoom controls */}
          <div className="absolute top-4 right-4 flex bg-muted rounded-lg border border-border overflow-hidden z-10">
            <button
              onClick={() => setZoom((z) => Math.max(MIN_ZOOM, +(z - ZOOM_STEP).toFixed(2)))}
              className="p-2 hover:bg-card text-muted-foreground transition-colors"
              title="Zoom Out"
            >
              <Minus className="h-4 w-4" />
            </button>
            <div className="w-px bg-border" />
            <button
              onClick={() => setZoom((z) => Math.min(MAX_ZOOM, +(z + ZOOM_STEP).toFixed(2)))}
              className="p-2 hover:bg-card text-muted-foreground transition-colors"
              title="Zoom In"
            >
              <Plus className="h-4 w-4" />
            </button>
            <div className="w-px bg-border" />
            <button
              onClick={() => setZoom(1)}
              className="p-2 hover:bg-card text-muted-foreground transition-colors"
              title="Reset View"
            >
              <Maximize className="h-4 w-4" />
            </button>
          </div>

          {/* Timeline track */}<div className="flex-1 flex items-center relative w-full mt-24 mb-8 overflow-x-auto no-scrollbar">
            <div
              className="relative w-full transition-transform duration-200 origin-left"
              style={{ minWidth: `${800 * zoom}px` }}
            >
              {/* Track line */}
              <div className="absolute top-1/2 left-0 right-0 h-1 bg-muted -translate-y-1/2 z-0">
                <div className="h-full bg-secondary/50 w-1/2" />
              </div>

              {/* Nodes */}
              <div className="flex justify-between items-center w-full z-10 px-12 relative py-6">
                {VERSIONS.map((version) => {
                  const isSelected = version.id === selectedId;
                  return (
                    <div
                      key={version.id}
                      className="relative flex flex-col items-center gap-2"
                    >
                      {/* Popover for selected node */}
                      {isSelected && !version.pending && (
                        <div className="absolute top-full mt-4 left-1/2 -translate-x-1/2 w-64 bg-card border border-accent shadow-[0_0_20px_rgba(6,182,212,0.3)] rounded-lg p-4 z-20">
                          <div className="flex justify-between items-start mb-2 border-b border-border pb-2">
                            <h4 className="text-base font-semibold text-foreground">
                              {version.label} Details
                            </h4>
                            <span className="text-[11px] font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
                              Selected
                            </span>
                          </div>
                          <p className="text-xs text-muted-foreground mb-3">
                            {version.stats.applied +
                              version.stats.retained +
                              version.stats.reverted +
                              version.stats.uncertain}{" "}
                            Total Changes
                          </p>
                          <div className="grid grid-cols-2 gap-2">
                            <div className="flex items-center gap-1.5 bg-[#22C55E]/10 px-2 py-1.5 rounded border border-[#22C55E]/30">
                              <CheckCircle2 className="h-3.5 w-3.5 text-[#22C55E]" />
                              <span className="text-[10px] text-foreground">
                                {version.stats.applied} Applied
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5 bg-[#3B82F6]/10 px-2 py-1.5 rounded border border-[#3B82F6]/30">
                              <Info className="h-3.5 w-3.5 text-[#3B82F6]" />
                              <span className="text-[10px] text-foreground">
                                {version.stats.retained} Retained
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5 bg-[#EF4444]/10 px-2 py-1.5 rounded border border-[#EF4444]/30">
                              <Undo2 className="h-3.5 w-3.5 text-[#EF4444]" />
                              <span className="text-[10px] text-foreground">
                                {version.stats.reverted} Reverted
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5 bg-[#F59E0B]/10 px-2 py-1.5 rounded border border-[#F59E0B]/30">
                              <HelpCircle className="h-3.5 w-3.5 text-[#F59E0B]" />
                              <span className="text-[10px] text-foreground">
                                {version.stats.uncertain} Uncertain
                              </span>
                            </div>
                          </div>
                          <div className="absolute bottom-full left-1/2 -translate-x-1/2 border-8 border-transparent border-b-border" />
                        </div>
                      )}

                      <button
                        onClick={() => !version.pending && setSelectedId(version.id)}
                        disabled={version.pending}
                        className={cn(
                          "rounded-full flex items-center justify-center relative z-10 transition-colors",
                          isSelected
                            ? "w-14 h-14 bg-card border-2 border-accent shadow-[0_0_20px_rgba(6,182,212,0.4)]"
                            : "w-12 h-12 bg-card border-2 border-border hover:border-primary",
                          version.pending && "border-dashed opacity-50 cursor-default"
                        )}
                      >
                        <span
                          className={cn(
                            "font-mono text-sm",
                            isSelected ? "text-foreground font-bold" : "text-muted-foreground"
                          )}
                        >
                          {version.label}
                        </span>
                        {isSelected && (
                          <span className="absolute inset-0 rounded-full border border-accent animate-ping opacity-20" />
                        )}
                      </button>
                      <span
                        className={cn(
                          "text-xs font-semibold",
                          isSelected ? "text-accent" : "text-muted-foreground"
                        )}
                      >
                        {version.sublabel}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Legend */}
          <div className="mt-auto pt-4 border-t border-border flex flex-wrap gap-4 items-center justify-center text-xs font-semibold">
            {LEGEND.map(({ label, icon: Icon, className }) => (
              <div key={label} className="flex items-center gap-1.5">
                <Icon className={cn("h-4 w-4", className)} />
                <span className="text-muted-foreground">{label}</span>
              </div>
            ))}
          </div>
        </section>

        {/* Corrections list */}
        <section className="bg-card/90 backdrop-blur-xl border border-border rounded-xl overflow-hidden flex flex-col">
          <div className="p-4 border-b border-border bg-card/50">
            <h3 className="text-base font-semibold text-foreground flex items-center gap-2">
              <ListChecks className="h-4 w-4 text-accent" />
              Correction Items — {selected.sublabel} ({selected.label})
            </h3>
          </div>
          <div className="flex-1 overflow-y-auto max-h-[420px]">
            {selected.corrections.length === 0 ? (
              <p className="text-sm text-muted-foreground italic p-6">
                No correction data for this version.
              </p>
            ) : (
              <table className="w-full text-left border-collapse">
                <thead className="bg-muted/50 text-xs text-muted-foreground sticky top-0 z-10">
                  <tr>
                    <th className="py-3 px-4 font-medium">Description</th>
                    <th className="py-3 px-4 font-medium w-32">Status</th>
                    <th className="py-3 px-4 font-medium w-24 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="text-sm text-foreground divide-y divide-border/50">
                  {selected.corrections.map((item) => {
                    const status = STATUS_CONFIG[item.status];
                    const StatusIcon = status.icon;
                    return (
                      <tr
                        key={item.id}
                        className="hover:bg-muted/30 transition-colors group"
                      >
                        <td className="py-3 px-4">{item.description}</td>
                        <td className="py-3 px-4">
                          <span
                            className={cn(
                              "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-xs font-medium",
                              status.className
                            )}
                          >
                            <StatusIcon className="h-3.5 w-3.5" />
                            {status.label}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-right">
                          <button className="text-muted-foreground hover:text-primary opacity-0 group-hover:opacity-100 transition-all">
                            <Search className="h-4 w-4" />
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        </section>
      </div>
    </AppShell>
  );
}
