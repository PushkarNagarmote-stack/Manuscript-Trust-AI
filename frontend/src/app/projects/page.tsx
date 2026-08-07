"use client";

import { useMemo, useState, useEffect, Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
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
  Eye,
  GitCompare,
  Trash2,
  X,
  Sparkles,
  Database,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { CreateProjectModal, type CreateProjectPayload } from "@/components/create-project-modal";
import { SEED_PROJECTS, Project as SQLProject } from "@/lib/db";

type SortKey = "updated" | "alpha" | "score";

const STATUS_CONFIG: Record<
  string,
  { label: string; icon: typeof CheckCircle2; className: string }
> = {
  ACTIVE: {
    label: "Active",
    icon: CheckCircle2,
    className: "border-[#065F46] bg-[#022C22]/50 text-[#34D399]",
  },
  COMPLETED: {
    label: "Completed",
    icon: CheckCircle2,
    className: "border-[#065F46] bg-[#022C22]/50 text-[#34D399]",
  },
  IN_REVIEW: {
    label: "In Review",
    icon: Clock,
    className: "border-[#9A3412] bg-[#431407]/50 text-[#FDBA74]",
  },
  PROCESSING: {
    label: "AI Processing",
    icon: Sparkles,
    className: "border-primary/50 bg-primary/10 text-primary",
  },
  ARCHIVED: {
    label: "Archived",
    icon: Archive,
    className: "border-border bg-muted/30 text-muted-foreground",
  },
};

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
        <p className="text-[9px] text-muted-foreground uppercase tracking-wider">Trust Score</p>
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

function TeamAvatars({ initials }: { initials: string[] }) {
  return (
    <div className="flex -space-x-2">
      {initials.map((initial) => (
        <div
          key={initial}
          className="w-8 h-8 rounded-full border-2 border-card bg-primary/20 flex items-center justify-center text-[10px] font-bold text-primary shrink-0"
        >
          {initial}
        </div>
      ))}
    </div>
  );
}

function ProjectsContent() {
  const searchParams = useSearchParams();
  const initialQ = searchParams?.get("q") || "";
  const [projectList, setProjectList] = useState<SQLProject[]>(SEED_PROJECTS);
  const [query, setQuery] = useState(initialQ);
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [sortBy, setSortBy] = useState<SortKey>("updated");
  const [modalOpen, setModalOpen] = useState(false);
  const [activeMenu, setActiveMenu] = useState<string | null>(null);

  useEffect(() => {
    const q = searchParams?.get("q");
    if (q) setQuery(q);
  }, [searchParams]);

  const visibleProjects = useMemo(() => {
    let list = projectList.filter((p) =>
      p.project_name.toLowerCase().includes(query.trim().toLowerCase()) ||
      p.description.toLowerCase().includes(query.trim().toLowerCase())
    );
    if (statusFilter !== "all") {
      list = list.filter((p) => p.status === statusFilter || p.analysis_status === statusFilter);
    }
    return [...list].sort((a, b) => {
      if (sortBy === "alpha") return a.project_name.localeCompare(b.project_name);
      if (sortBy === "score") return b.trust_score - a.trust_score;
      return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime();
    });
  }, [projectList, query, statusFilter, sortBy]);

  const handleDelete = (id: string) => {
    setProjectList((prev) => prev.filter((p) => p.id !== id));
    setActiveMenu(null);
  };

  const handleCreate = (payload: CreateProjectPayload) => {
    const newProject: SQLProject = {
      id: `prj-${Math.floor(1000 + Math.random() * 9000)}-uuid`,
      organization_id: "org-7729-uuid",
      owner_id: "usr-001-uuid",
      project_name: payload.name,
      description: payload.description || "Newly created manuscript verification project.",
      status: "ACTIVE",
      analysis_status: "COMPLETED",
      trust_score: 95.0,
      updated_at: new Date().toISOString(),
    };
    setProjectList((prev) => [newProject, ...prev]);
  };

  return (
    <AppShell>
      <div className="space-y-6 max-w-[1440px] mx-auto pb-8 animate-fade-in">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 animate-slide-up">
          <div>
            <div className="flex items-center gap-2 text-primary text-xs font-semibold uppercase tracking-wider mb-1">
              <Database className="h-4 w-4" /> PostgreSQL Table: <code className="font-mono bg-muted px-1.5 py-0.5 rounded">projects</code>
            </div>
            <h2 className="text-3xl font-bold text-foreground mb-2">Project Repositories</h2>
            <p className="text-muted-foreground">
              Manage and analyze manuscript integrity records stored in the relational schema.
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
              placeholder="Filter SQL projects..."
              className="w-full h-12 pl-10 pr-4 rounded-lg bg-card/90 backdrop-blur-xl border border-border text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary transition-colors placeholder:text-muted-foreground"
            />
          </div>

          <div className="relative">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="appearance-none h-12 pl-4 pr-10 rounded-lg bg-card/90 backdrop-blur-xl border border-border text-sm text-foreground focus:outline-none focus:border-primary cursor-pointer"
            >
              <option value="all">Status: All</option>
              <option value="ACTIVE">Status: Active</option>
              <option value="IN_REVIEW">Status: In Review</option>
              <option value="PROCESSING">Status: Processing</option>
              <option value="ARCHIVED">Status: Archived</option>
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
          {visibleProjects.map((project, idx) => {
            const statusKey = project.analysis_status || project.status;
            const status = STATUS_CONFIG[statusKey] || STATUS_CONFIG.ACTIVE;
            const StatusIcon = status.icon;
            const archived = project.status === "ARCHIVED";
            return (
              <article
                key={project.id}
                className={cn(
                  "bg-card/90 backdrop-blur-xl border border-border rounded-xl p-5 flex flex-col gap-4 transition-all duration-300 hover:-translate-y-1.5 hover:border-secondary/50 hover:shadow-[0_10px_25px_rgba(6,182,212,0.15)] relative group animate-slide-up",
                  `stagger-${(idx % 5) + 1}`
                )}
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h4 className="text-xl font-semibold text-foreground mb-1">
                      {project.project_name}
                    </h4>
                    <p className="text-xs font-mono text-muted-foreground mb-3">
                      ID: {project.id}
                    </p>
                    <div
                      className={cn(
                        "inline-flex items-center gap-1.5 px-2.5 py-1 rounded border text-[11px] font-semibold",
                        status.className
                      )}
                    >
                      <StatusIcon className="h-3.5 w-3.5" />
                      {status.label}
                    </div>
                  </div>
                  <div className="relative">
                    <button
                      className="text-muted-foreground hover:text-foreground p-1.5 rounded hover:bg-muted/50 transition-colors"
                      aria-label="More actions"
                      onClick={(e) => {
                        e.stopPropagation();
                        setActiveMenu(activeMenu === project.id ? null : project.id);
                      }}
                    >
                      <MoreVertical className="h-5 w-5" />
                    </button>
                    {activeMenu === project.id && (
                      <div className="absolute right-0 top-10 z-30 w-44 bg-card border border-border rounded-lg shadow-xl text-sm overflow-hidden text-left">
                        <Link
                          href="/trust-report"
                          className="flex items-center gap-2 px-4 py-2.5 hover:bg-muted text-foreground transition-colors"
                          onClick={() => setActiveMenu(null)}
                        >
                          <Eye className="h-4 w-4 text-primary" />
                          View Report
                        </Link>
                        <Link
                          href="/comparison"
                          className="flex items-center gap-2 px-4 py-2.5 hover:bg-muted text-foreground transition-colors"
                          onClick={() => setActiveMenu(null)}
                        >
                          <GitCompare className="h-4 w-4 text-accent" />
                          Compare Versions
                        </Link>
                        <button
                          className="w-full flex items-center gap-2 px-4 py-2.5 hover:bg-destructive/10 text-destructive transition-colors text-left"
                          onClick={() => handleDelete(project.id)}
                        >
                          <Trash2 className="h-4 w-4" />
                          Delete Project
                        </button>
                        <button
                          className="absolute top-1 right-1 p-1 text-muted-foreground hover:text-foreground"
                          onClick={() => setActiveMenu(null)}
                        >
                          <X className="h-3 w-3" />
                        </button>
                      </div>
                    )}
                  </div>
                </div>

                <p className="text-xs text-muted-foreground line-clamp-2">
                  {project.description}
                </p>

                <div className="grid grid-cols-2 gap-4 pt-2">
                  <div className="flex items-center gap-2">
                    <FileText className="h-5 w-5 text-primary" />
                    <div>
                      <p className="font-mono text-sm text-foreground">
                        4 Versions
                      </p>
                      <p className="text-[10px] text-muted-foreground">document_versions</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Clock className="h-5 w-5 text-muted-foreground" />
                    <div>
                      <p className="font-mono text-xs text-foreground">
                        {new Date(project.updated_at).toLocaleDateString()}
                      </p>
                      <p className="text-[10px] text-muted-foreground">Updated At</p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between pt-4 border-t border-border/60 mt-auto">
                  <TeamAvatars initials={["SM", "AK"]} />
                  <ScoreRing score={project.trust_score} dim={archived} />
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
export default function ProjectsPage() {
  return (
    <Suspense fallback={<div className="flex items-center justify-center h-64"><div className="text-muted-foreground text-sm">Loading projects...</div></div>}>
      <ProjectsContent />
    </Suspense>
  );
}
