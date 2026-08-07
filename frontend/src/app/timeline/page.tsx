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
  Database,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import {
  SEED_DOCUMENT_VERSIONS,
  SEED_CORRECTIONS,
  SEED_CORRECTION_TRACKING,
} from "@/lib/db";

type CorrectionStatus = "Applied" | "Retained" | "Reverted" | "Uncertain";

const STATUS_CONFIG: Record<
  CorrectionStatus,
  { label: string; icon: typeof CheckCircle2; className: string }
> = {
  Applied: {
    label: "Applied",
    icon: CheckCircle2,
    className: "bg-[#22C55E]/10 text-[#22C55E] border-[#22C55E]/20",
  },
  Retained: {
    label: "Retained",
    icon: Info,
    className: "bg-[#3B82F6]/10 text-[#3B82F6] border-[#3B82F6]/20",
  },
  Reverted: {
    label: "Reverted",
    icon: Undo2,
    className: "bg-[#EF4444]/10 text-[#EF4444] border-[#EF4444]/20",
  },
  Uncertain: {
    label: "Uncertain",
    icon: HelpCircle,
    className: "bg-[#F59E0B]/10 text-[#F59E0B] border-[#F59E0B]/20",
  },
};

const LEGEND = [
  { label: "Applied", icon: CheckCircle2, className: "text-[#22C55E]" },
  { label: "Retained", icon: Info, className: "text-[#3B82F6]" },
  { label: "Reverted", icon: Undo2, className: "text-[#EF4444]" },
  { label: "Uncertain", icon: HelpCircle, className: "text-[#F59E0B]" },
];

const ZOOM_STEP = 0.25;
const MIN_ZOOM = 1;
const MAX_ZOOM = 2.5;

export default function TimelinePage() {
  const [selectedVersionId, setSelectedVersionId] = useState<string>("ver-103-uuid");
  const [zoom, setZoom] = useState(1);

  const selectedVersion =
    SEED_DOCUMENT_VERSIONS.find((v) => v.id === selectedVersionId) ||
    SEED_DOCUMENT_VERSIONS[2];

  // Join correction_tracking with corrections table for selected version
  const trackingForVersion = SEED_CORRECTION_TRACKING.filter(
    (t) => t.version_id === selectedVersionId
  );

  const versionCorrections = trackingForVersion.map((trk) => {
    const corr = SEED_CORRECTIONS.find((c) => c.id === trk.correction_id);
    return {
      trackingId: trk.id,
      description: corr ? corr.correction_text : "Intended manuscript correction",
      status: trk.status as CorrectionStatus,
      confidence: trk.confidence,
    };
  });

  const versionStats = {
    applied: trackingForVersion.filter((t) => t.status === "Applied").length,
    retained: trackingForVersion.filter((t) => t.status === "Retained").length,
    reverted: trackingForVersion.filter((t) => t.status === "Reverted").length,
    uncertain: trackingForVersion.filter((t) => t.status === "Uncertain").length,
  };

  return (
    <AppShell>
      <div className="flex flex-col gap-8 animate-fade-in max-w-[1600px] mx-auto">


        <div className="animate-slide-up">
          <div className="flex items-center gap-2 text-primary text-xs font-semibold uppercase tracking-wider mb-1">
            <Database className="h-4 w-4" /> PostgreSQL Schema: <code className="font-mono bg-muted px-1.5 py-0.5 rounded">document_versions</code> &amp; <code className="font-mono bg-muted px-1.5 py-0.5 rounded">correction_tracking</code>
          </div>
          <h2 className="text-3xl font-semibold text-foreground">
            Version Timeline &amp; Correction Tracking
          </h2>
          <p className="text-muted-foreground mt-2">
            Chronological audit trail of document versions and tracking states.
          </p>
        </div>

        {/* Timeline canvas */}
        <section className="bg-card/90 backdrop-blur-xl border border-border rounded-xl p-6 relative flex flex-col min-h-[400px] animate-slide-up stagger-1 hover:border-primary/40 transition-all duration-300">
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

          {/* Timeline track */}
          <div className="flex-1 flex items-center relative w-full mt-24 mb-8 overflow-x-auto no-scrollbar">
            <div
              className="relative w-full transition-transform duration-200 origin-left"
              style={{ minWidth: `${800 * zoom}px` }}
            >
              {/* Track line */}
              <div className="absolute top-1/2 left-0 right-0 h-1 bg-muted -translate-y-1/2 z-0">
                <div className="h-full bg-secondary/50 w-3/4" />
              </div>

              {/* Nodes */}
              <div className="flex justify-between items-center w-full z-10 px-12 relative py-6">
                {SEED_DOCUMENT_VERSIONS.map((version) => {
                  const isSelected = version.id === selectedVersionId;
                  return (
                    <div
                      key={version.id}
                      className="relative flex flex-col items-center gap-2"
                    >
                      {/* Popover for selected node */}
                      {isSelected && (
                        <div className="absolute top-full mt-4 left-1/2 -translate-x-1/2 w-64 bg-card border border-accent shadow-[0_0_20px_rgba(6,182,212,0.3)] rounded-lg p-4 z-20 animate-scale-up">
                          <div className="flex justify-between items-start mb-2 border-b border-border pb-2">
                            <div>
                              <h4 className="text-base font-semibold text-foreground">
                                {version.label} ({version.sublabel})
                              </h4>
                              <p className="text-[10px] font-mono text-muted-foreground">
                                UUID: {version.id}
                              </p>
                            </div>
                            <span className="text-[11px] font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
                              Selected
                            </span>
                          </div>
                          <p className="text-xs text-muted-foreground mb-3">
                            Sequence Order: {version.manual_order}
                          </p>
                          <div className="grid grid-cols-2 gap-2">
                            <div className="flex items-center gap-1.5 bg-[#22C55E]/10 px-2 py-1.5 rounded border border-[#22C55E]/30">
                              <CheckCircle2 className="h-3.5 w-3.5 text-[#22C55E]" />
                              <span className="text-[10px] text-foreground">
                                {versionStats.applied} Applied
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5 bg-[#3B82F6]/10 px-2 py-1.5 rounded border border-[#3B82F6]/30">
                              <Info className="h-3.5 w-3.5 text-[#3B82F6]" />
                              <span className="text-[10px] text-foreground">
                                {versionStats.retained} Retained
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5 bg-[#EF4444]/10 px-2 py-1.5 rounded border border-[#EF4444]/30">
                              <Undo2 className="h-3.5 w-3.5 text-[#EF4444]" />
                              <span className="text-[10px] text-foreground">
                                {versionStats.reverted} Reverted
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5 bg-[#F59E0B]/10 px-2 py-1.5 rounded border border-[#F59E0B]/30">
                              <HelpCircle className="h-3.5 w-3.5 text-[#F59E0B]" />
                              <span className="text-[10px] text-foreground">
                                {versionStats.uncertain} Uncertain
                              </span>
                            </div>
                          </div>
                          <div className="absolute bottom-full left-1/2 -translate-x-1/2 border-8 border-transparent border-b-border" />
                        </div>
                      )}

                      <button
                        onClick={() => setSelectedVersionId(version.id)}
                        className={cn(
                          "rounded-full flex items-center justify-center relative z-10 transition-colors cursor-pointer",
                          isSelected
                            ? "w-14 h-14 bg-card border-2 border-accent shadow-[0_0_20px_rgba(6,182,212,0.4)]"
                            : "w-12 h-12 bg-card border-2 border-border hover:border-primary"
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
              Correction Tracking Items — {selectedVersion.sublabel} ({selectedVersion.label})
            </h3>
          </div>
          <div className="flex-1 overflow-y-auto max-h-[420px]">
            {versionCorrections.length === 0 ? (
              <p className="text-sm text-muted-foreground italic p-6">
                No tracked corrections for version UUID: <code className="font-mono">{selectedVersion.id}</code>.
              </p>
            ) : (
              <table className="w-full text-left border-collapse">
                <thead className="bg-muted/50 text-xs text-muted-foreground sticky top-0 z-10">
                  <tr>
                    <th className="py-3 px-4 font-medium">Correction Text (SQL Table)</th>
                    <th className="py-3 px-4 font-medium w-32">Tracking Status</th>
                    <th className="py-3 px-4 font-medium w-32 text-right">Confidence</th>
                  </tr>
                </thead>
                <tbody className="text-sm text-foreground divide-y divide-border/50">
                  {versionCorrections.map((item) => {
                    const status = STATUS_CONFIG[item.status] || STATUS_CONFIG.Applied;
                    const StatusIcon = status.icon;
                    return (
                      <tr
                        key={item.trackingId}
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
                        <td className="py-3 px-4 text-right font-mono text-xs text-accent font-bold">
                          {Math.round(item.confidence * 100)}%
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
