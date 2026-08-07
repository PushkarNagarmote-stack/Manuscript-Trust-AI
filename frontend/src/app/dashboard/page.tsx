"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Folder,
  History,
  Brain,
  ShieldCheck,
  FileText,
  TrendingUp,
  Minus,
  Download,
  Plus,
  ArrowRight,
  CheckCircle2,
  Clock,
  Sparkles,
  FileSearch,
  Beaker,
  Share2,
  MoreVertical,
  ChevronLeft,
  ChevronRight,
  X,
  Eye,
  Trash2,
  Edit,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn, formatDateTime } from "@/lib/utils";
import { SEED_PROJECTS, getDatabaseStats, Project as SQLProject } from "@/lib/db";

const STATUS_CONFIG: Record<
  string,
  { label: string; icon: typeof CheckCircle2; className: string; barClassName: string }
> = {
  COMPLETED: {
    label: "Completed",
    icon: CheckCircle2,
    className: "bg-accent/10 border-accent/20 text-accent",
    barClassName: "bg-accent",
  },
  IN_REVIEW: {
    label: "In Review",
    icon: Clock,
    className: "bg-secondary/10 border-secondary/20 text-secondary-foreground",
    barClassName: "bg-secondary",
  },
  PROCESSING: {
    label: "AI Processing",
    icon: Sparkles,
    className: "bg-primary/10 border-primary/20 text-primary",
    barClassName: "bg-primary",
  },
};

export default function DashboardPage() {
  const [page, setPage] = useState(1);
  const [projectsList, setProjectsList] = useState<SQLProject[]>(SEED_PROJECTS);
  const [activeMenu, setActiveMenu] = useState<string | null>(null);
  const [showExportToast, setShowExportToast] = useState(false);

  const totalProjects = projectsList.length;
  const avgTrust = Math.round(
    projectsList.reduce((acc, p) => acc + p.trust_score, 0) / (totalProjects || 1)
  );

  const stats = [
    {
      label: "Active Projects",
      value: `${totalProjects}`,
      icon: Folder,
      trend: "+12%",
      trendType: "up" as const,
    },
    {
      label: "Doc Versions",
      value: "5",
      icon: History,
      trend: "+8%",
      trendType: "up" as const,
    },
    {
      label: "Avg. Trust Score",
      value: `${avgTrust}`,
      suffix: "/100",
      icon: Brain,
      trend: "+3%",
      trendType: "up" as const,
    },
    {
      label: "Report Integrity",
      value: "98.4",
      suffix: "%",
      icon: ShieldCheck,
      trend: "Stable",
      trendType: "flat" as const,
    },
    {
      label: "Reports Generated",
      value: "45",
      icon: FileText,
      trend: "+15%",
      trendType: "up" as const,
    },
  ];

  const handleExportData = () => {
    setShowExportToast(true);
    setTimeout(() => setShowExportToast(false), 3000);
    const csv =
      "Project_ID,Project_Name,Status,Analysis_Status,Trust_Score,Updated_At\n" +
      projectsList
        .map(
          (p) =>
            `${p.id},"${p.project_name}",${p.status},${p.analysis_status},${p.trust_score},${p.updated_at}`
        )
        .join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "manuscripttrust_postgres_export.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDelete = (id: string) => {
    setProjectsList((prev) => prev.filter((p) => p.id !== id));
    setActiveMenu(null);
  };

  return (
    <AppShell>
      {/* Export Toast */}
      {showExportToast && (
        <div className="fixed top-16 right-4 z-50 bg-card border border-accent/50 text-accent rounded-lg px-4 py-3 text-sm font-semibold shadow-xl flex items-center gap-2 animate-in slide-in-from-right-5">
          <CheckCircle2 className="h-4 w-4" />
          PostgreSQL data exported to CSV!
        </div>
      )}

      <div className="max-w-[1600px] mx-auto space-y-8 animate-fade-in">
        {/* Page header */}
        <div className="flex justify-between items-end flex-wrap gap-4 animate-slide-up">
          <div>
            <h2 className="text-4xl font-bold text-foreground mb-2">Dashboard</h2>
            <p className="text-lg text-muted-foreground">
              Real-time overview of manuscript integrity pipelines powered by PostgreSQL store.
            </p>
          </div>
          <div className="flex gap-2">
            <Button
              onClick={handleExportData}
              variant="outline"
              className="h-12 px-6 gap-2 border-border text-primary hover:bg-muted"
            >
              <Download className="h-4 w-4" />
              Export SQL Data
            </Button>
            <Link href="/upload">
              <Button className="h-12 px-6 gap-2 bg-primary hover:bg-primary/90 text-primary-foreground">
                <Plus className="h-4 w-4" />
                New Analysis
              </Button>
            </Link>
          </div>
        </div>



        {/* Stat cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {stats.map(({ label, value, suffix, icon: Icon, trend, trendType }, idx) => (
            <div
              key={label}
              className={cn(
                "bg-card/70 backdrop-blur-xl border border-border rounded-2xl p-6 flex flex-col justify-between hover:-translate-y-1.5 hover:border-primary/60 hover:shadow-[0_10px_30px_rgba(37,99,235,0.15)] transition-all duration-300 shadow-lg animate-slide-up",
                `stagger-${(idx % 5) + 1}`
              )}
            >
              <div className="flex justify-between items-start mb-4">
                <span className="text-xs uppercase tracking-wider text-muted-foreground">
                  {label}
                </span>
                <Icon className="h-5 w-5 text-primary" />
              </div>
              <div>
                <div className="text-4xl font-bold text-foreground mb-1 font-mono">
                  {value}
                  {suffix && (
                    <span className="text-xl text-muted-foreground">{suffix}</span>
                  )}
                </div>
                <div
                  className={cn(
                    "flex items-center gap-1 text-xs font-semibold",
                    trendType === "up" ? "text-accent" : "text-muted-foreground"
                  )}
                >
                  {trendType === "up" ? (
                    <TrendingUp className="h-3.5 w-3.5" />
                  ) : (
                    <Minus className="h-3.5 w-3.5" />
                  )}
                  <span>
                    {trend}{" "}
                    <span className="text-muted-foreground font-normal ml-1">
                      vs SQL baseline
                    </span>
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Recent projects table */}
        <div className="bg-card/70 backdrop-blur-xl border border-border rounded-2xl shadow-xl overflow-hidden animate-slide-up stagger-3">
          <div className="p-6 border-b border-border flex justify-between items-center bg-card/50">
            <div>
              <h3 className="text-lg font-semibold text-foreground">
                PostgreSQL Project Repositories
              </h3>
              <p className="text-sm text-muted-foreground mt-1">
                Live query results from SQL <code className="font-mono text-primary">projects</code> &amp; <code className="font-mono text-primary">trust_reports</code>.
              </p>
            </div>
            <Link
              href="/projects"
              className="text-primary hover:text-accent text-sm font-semibold flex items-center gap-2 transition-colors"
            >
              View All Projects
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          <div className="w-full overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-border bg-muted/30">
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap">
                    Project Name &amp; UUID
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap">
                    Analysis Status
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-right">
                    Trust Score
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-right">
                    Last Updated (SQL Timestamp)
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-center">
                    Action
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/50">
                {projectsList.map((project) => {
                  const statusKey = project.analysis_status;
                  const status = STATUS_CONFIG[statusKey] || STATUS_CONFIG.COMPLETED;
                  const StatusIcon = status.icon;
                  const isProcessing = project.analysis_status === "PROCESSING";
                  const isMenuOpen = activeMenu === project.id;

                  return (
                    <tr
                      key={project.id}
                      className="hover:bg-muted/40 transition-colors group"
                    >
                      <td className="p-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded bg-muted border border-border flex items-center justify-center text-primary font-bold">
                            <FileText className="h-5 w-5" />
                          </div>
                          <div>
                            <div className="text-foreground font-semibold">
                              {project.project_name}
                            </div>
                            <div className="text-xs font-mono text-muted-foreground mt-0.5">
                              UUID: {project.id}
                            </div>
                          </div>
                        </div>
                      </td>
                      <td className="p-6 py-4">
                        <span
                          className={cn(
                            "inline-flex items-center gap-1.5 px-3 py-1 rounded-full border text-xs font-semibold",
                            status.className
                          )}
                        >
                          <StatusIcon
                            className={cn(
                              "h-3.5 w-3.5",
                              isProcessing && "animate-pulse"
                            )}
                          />
                          {status.label}
                        </span>
                      </td>
                      <td className="p-6 py-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <span className="font-mono font-bold text-foreground">
                            {project.trust_score}%
                          </span>
                          <div className="w-16 h-1.5 bg-muted rounded-full overflow-hidden relative">
                            <div
                              className={cn("h-full", status.barClassName)}
                              style={{ width: `${project.trust_score}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td className="p-6 py-4 text-right font-mono text-xs text-muted-foreground">
                        {formatDateTime(project.updated_at)}
                      </td>
                      <td className="p-6 py-4 text-center relative">
                        <button
                          onClick={() => setActiveMenu(isMenuOpen ? null : project.id)}
                          className="text-muted-foreground hover:text-primary transition-colors p-2 rounded-full hover:bg-muted"
                        >
                          <MoreVertical className="h-4 w-4" />
                        </button>
                        {isMenuOpen && (
                          <div className="absolute right-6 top-10 z-30 w-48 bg-card border border-border rounded-lg shadow-xl text-sm overflow-hidden text-left">
                            <Link
                              href="/trust-report"
                              className="flex items-center gap-2 px-4 py-2.5 hover:bg-muted text-foreground transition-colors"
                              onClick={() => setActiveMenu(null)}
                            >
                              <Eye className="h-4 w-4 text-primary" />
                              View Trust Report
                            </Link>
                            <Link
                              href="/comparison"
                              className="flex items-center gap-2 px-4 py-2.5 hover:bg-muted text-foreground transition-colors"
                              onClick={() => setActiveMenu(null)}
                            >
                              <Edit className="h-4 w-4 text-accent" />
                              Compare Candidates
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
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="p-4 border-t border-border bg-card/30 flex justify-between items-center">
            <span className="text-sm text-muted-foreground">
              Page {page} — Query returned {projectsList.length} rows from <code className="font-mono text-primary">projects</code> table
            </span>
            <div className="flex gap-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="w-8 h-8 rounded border border-border flex items-center justify-center text-muted-foreground disabled:opacity-50 hover:text-primary hover:border-primary transition-colors"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <button
                onClick={() => setPage((p) => p + 1)}
                className="w-8 h-8 rounded border border-border flex items-center justify-center text-muted-foreground hover:text-primary hover:border-primary transition-colors"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}