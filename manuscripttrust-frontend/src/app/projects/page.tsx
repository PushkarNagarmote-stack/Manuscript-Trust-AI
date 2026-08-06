"use client";

import { useMemo, useState } from "react";
import {
  Plus,
  Search,
  ChevronDown,
  MoreVertical,
  FileText,
  Clock,
  CheckCircle2,
  Archive,
  ArrowUpDown,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { CreateProjectModal, type CreateProjectPayload } from "@/components/create-project-modal";

type ProjectStatus = "active" | "in_review" | "archived";

type Project = {
  id: string;
  name: string;
  status: ProjectStatus;
  versions: number;
  updatedAt: number; // epoch ms, drives sorting
  updatedLabel: string; // display string, matches mockup ("2 hrs ago")
  team: string[]; // initials
  extraTeamCount: number;
  score: number;
};

const STATUS_CONFIG: Record<
  ProjectStatus,
  { label: string; icon: typeof CheckCircle2; className: string }
> = {
  active: {
    label: "Active",
    icon: CheckCircle2,
    className: "border-[#065F46] bg-[#022C22]/50 text-[#34D399]",
  },
  in_review: {
    label: "In Review",
    icon: Clock,
    className: "border-[#9A3412] bg-[#431407]/50 text-[#FDBA74]",
  },
  archived: {
    label: "Archived",
    icon: Archive,
    className: "border-border bg-muted/30 text-muted-foreground",
  },
};

const PROJECTS: Project[] = [
  {
    id: "q3-financial-disclosures",
    name: "Q3 Financial Disclosures",
    status: "active",
    versions: 14,
    updatedAt: Date.now() - 2 * 60 * 60 * 1000,
    updatedLabel: "2 hrs ago",
    team: ["SM", "AK"],
    extraTeamCount: 2,
    score: 98,
  },
  {
    id: "annual-csr-report",
    name: "Annual CSR Report",
    status: "in_review",
    versions: 3,
    updatedAt: Date.now() - 24 * 60 * 60 * 1000,
    updatedLabel: "1 day ago",
    team: ["JR"],
    extraTeamCount: 0,
    score: 74,
  },
  {
    id: "internal-audit-23",
    name: "Internal Audit '23",
    status: "archived",
    versions: 42,
    updatedAt: Date.now() - 120 * 24 * 60 * 60 * 1000,
    updatedLabel: "4 mos ago",
    team: ["SM", "AK"],
    extraTeamCount: 0,
    score: 100,
  },
];

type SortKey = "updated" | "alpha" | "score";

// Ring math (r=15.9155, circumference ≈ 100 for a 0-100 scale) — same
// real-SVG-math approach as the Trust Report confidence ring, driven by
// the project's `score` instead of a hardcoded stroke-dasharray.
const RING_RADIUS = 15.9155;
const RING_CIRCUMFERENCE = 2 * Math.PI * RING_RADIUS;

function ScoreRing({ score, dim = false }: { score: number; dim?: boolean }) {
  const dashOffset = RING_CIRCUMFERENCE * (1 - score / 100);
  return (
    <div className={cn("flex items-center gap-2", dim && "opacity-50")}>
      <div className="text-right">
        <p
          className={cn(
            "font-mono text-sm font-bold",
            dim
              ? "text-foreground"
              : "text-transparent bg-clip-text bg-gradient-to-r from-[#A855F7] to-[#06B6D4]"
          )}
        >
          {score}%
        </p>
        <p className="text-[9px] text-muted-foreground uppercase tracking-wider">AI Score</p>
      </div>
      <svg className="w-10 h-10 -rotate-90" viewBox="0 0 36 36">
        <circle
          cx="18"
          cy="18"
          r={RING_RADIUS}
          fill="none"
          stroke="currentColor"
          strokeWidth="3"
          className="text-muted"
        />
        <circle
          cx="18"
          cy="18"
          r={RING_RADIUS}
          fill="none"
          stroke={dim ? "currentColor" : "url(#scoreRingGradient)"}
          strokeWidth="3"
          strokeLinecap="round"
          strokeDasharray={RING_CIRCUMFERENCE}
          strokeDashoffset={dashOffset}
          className={dim ? "text-foreground" : undefined}
        />
        <defs>
          <linearGradient id="scoreRingGradient" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#A855F7" />
            <stop offset="100%" stopColor="#06B6D4" />
          </linearGradient>
        </defs>
      </svg>
    </div>
  );
}

function TeamAvatars({ initials, extraCount }: { initials: string[]; extraCount: number }) {
  return (
    <div className="flex -space-x-2">
      {initials.map((initial) => (
        <div
          key={initial}
          className="w-8 h-8 rounded-full border-2 border-card bg-muted flex items-center justify-center text-[10px] font-semibold text-foreground shrink-0"
        >
          {initial}
        </div>
      ))}
      {extraCount > 0 && (
        <div className="w-8 h-8 rounded-full border-2 border-card bg-muted flex items-center justify-center text-[10px] font-bold text-foreground shrink-0">
          +{extraCount}
        </div>
      )}
    </div>
  );
}

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>(PROJECTS);
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<ProjectStatus | "all">("all");
  const [sortBy, setSortBy] = useState<SortKey>("updated");
  const [modalOpen, setModalOpen] = useState(false);

  const visibleProjects = useMemo(() => {
    let list = projects.filter((p) =>
      p.name.toLowerCase().includes(query.trim().toLowerCase())
    );
    if (statusFilter !== "all") {
      list = list.filter((p) => p.status === statusFilter);
    }
    return [...list].sort((a, b) => {
      if (sortBy === "alpha") return a.name.localeCompare(b.name);
      if (sortBy === "score") return b.score - a.score;
      return b.updatedAt - a.updatedAt;
    });
  }, [projects, query, statusFilter, sortBy]);

  const handleCreate = (payload: CreateProjectPayload) => {
    setProjects((prev) => [
      {
        id: payload.name.toLowerCase().replace(/\s+/g, "-"),
        name: payload.name,
        status: "active",
        versions: 0,
        updatedAt: Date.now(),
        updatedLabel: "just now",
        team: payload.team.slice(0, 2).map((m) => m.email.slice(0, 2).toUpperCase()),
        extraTeamCount: Math.max(0, payload.team.length - 2),
        score: 0,
      },
      ...prev,
    ]);
  };

  return (
    <AppShell>
      <div className="space-y-6 max-w-[1440px] mx-auto pb-8">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h2 className="text-3xl font-bold text-foreground mb-2">Projects</h2>
            <p className="text-muted-foreground">
              Manage and analyze your editorial intelligence repositories.
            </p>
          </div>
          <button
            onClick={() => setModalOpen(true)}
            className="h-12 px-6 rounded-lg bg-primary text-primary-foreground text-sm font-semibold flex items-center gap-2 hover:bg-primary/90 transition-colors active:scale-95 shrink-0"
          >
            <Plus className="h-4 w-4" />
            New Project
          </button>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative min-w-[240px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter projects..."
              className="w-full h-12 pl-10 pr-4 rounded-lg bg-card/90 backdrop-blur-xl border border-border text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary transition-colors placeholder:text-muted-foreground"
            />
          </div>

          <div className="relative">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as ProjectStatus | "all")}
              className="appearance-none h-12 pl-4 pr-10 rounded-lg bg-card/90 backdrop-blur-xl border border-border text-sm text-foreground focus:outline-none focus:border-primary cursor-pointer"
            >
              <option value="all">Status: All</option>
              <option value="active">Status: Active</option>
              <option value="in_review">Status: In Review</option>
              <option value="archived">Status: Archived</option>
            </select>
            <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground pointer-events-none" />
          </div>

          <div className="relative ml-auto">
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as SortKey)}
              className="appearance-none h-12 pl-4 pr-10 rounded-lg bg-card/90 backdrop-blur-xl border border-border text-sm text-foreground focus:outline-none focus:border-primary cursor-pointer"
            >
              <option value="updated">Sort: Last Updated</option>
              <option value="alpha">Sort: Alphabetical</option>
              <option value="score">Sort: Trust Score</option>
            </select>
            <ArrowUpDown className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground pointer-events-none" />
          </div>
        </div>

        {/* Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {visibleProjects.map((project) => {
            const status = STATUS_CONFIG[project.status];
            const StatusIcon = status.icon;
            const archived = project.status === "archived";
            return (
              <article
                key={project.id}
                className="bg-card/90 backdrop-blur-xl border border-border rounded-xl p-4 flex flex-col gap-4 transition-transform duration-200 hover:-translate-y-1 hover:border-secondary/30 cursor-pointer group"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h4 className="text-xl font-semibold text-foreground mb-2">
                      {project.name}
                    </h4>
                    <div
                      className={cn(
                        "inline-flex items-center gap-1.5 px-2 py-1 rounded border text-[11px] font-semibold",
                        status.className
                      )}
                    >
                      <StatusIcon className="h-3.5 w-3.5" />
                      {status.label}
                    </div>
                  </div>
                  <button
                    className="text-muted-foreground hover:text-foreground p-1 rounded hover:bg-muted/50 transition-colors"
                    aria-label="More actions"
                  >
                    <MoreVertical className="h-5 w-5" />
                  </button>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="flex items-center gap-2">
                    <FileText className="h-5 w-5 text-primary" />
                    <div>
                      <p className="font-mono text-sm text-foreground">
                        {project.versions} {project.versions === 1 ? "Version" : "Versions"}
                      </p>
                      <p className="text-[10px] text-muted-foreground">Uploaded</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Clock className="h-5 w-5 text-muted-foreground" />
                    <div>
                      <p className="font-mono text-sm text-foreground">{project.updatedLabel}</p>
                      <p className="text-[10px] text-muted-foreground">Last Updated</p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between pt-4 border-t border-border/60 mt-auto">
                  <TeamAvatars initials={project.team} extraCount={project.extraTeamCount} />
                  <ScoreRing score={project.score} dim={archived} />
                </div>
              </article>
            );
          })}

          {visibleProjects.length === 0 && (
            <div className="col-span-full text-center py-16 text-muted-foreground text-sm">
              No projects match your filters.
            </div>
          )}
        </div>
      </div>

      <CreateProjectModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onCreate={handleCreate}
      />
    </AppShell>
  );
}
