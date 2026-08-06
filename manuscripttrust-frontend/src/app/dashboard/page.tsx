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
  FolderKanban,
  FileSearch,
  Beaker,
  Share2,
  MoreVertical,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const STATS = [
  {
    label: "Projects",
    value: "128",
    icon: Folder,
    trend: "+12%",
    trendType: "up" as const,
  },
  {
    label: "Versions",
    value: "1,024",
    icon: History,
    trend: "+5%",
    trendType: "up" as const,
  },
  {
    label: "Avg. AI Score",
    value: "92",
    suffix: "/100",
    icon: Brain,
    trend: "+2%",
    trendType: "up" as const,
  },
  {
    label: "Trust Score",
    value: "98.4",
    suffix: "%",
    icon: ShieldCheck,
    trend: "Stable",
    trendType: "flat" as const,
  },
  {
    label: "Reports Gen.",
    value: "45",
    icon: FileText,
    trend: "+8%",
    trendType: "up" as const,
  },
];

type ProjectStatus = "verified" | "in-review" | "processing";

const PROJECTS: {
  name: string;
  id: string;
  icon: typeof FileText;
  status: ProjectStatus;
  versions: number;
  score: number | null;
  updated: string;
}[] = [
  {
    name: "Q3 Financial Disclosures",
    id: "PRJ-8821",
    icon: FileText,
    status: "verified",
    versions: 14,
    score: 98,
    updated: "2 hrs ago",
  },
  {
    name: "Alpha Protocol Specs",
    id: "PRJ-8819",
    icon: FileSearch,
    status: "in-review",
    versions: 7,
    score: 74,
    updated: "5 hrs ago",
  },
  {
    name: "Project Nexus Whitepaper",
    id: "PRJ-8815",
    icon: Beaker,
    status: "processing",
    versions: 32,
    score: null,
    updated: "Just now",
  },
  {
    name: "Vendor Security Audits",
    id: "PRJ-8802",
    icon: Share2,
    status: "verified",
    versions: 3,
    score: 100,
    updated: "1 day ago",
  },
];

const STATUS_CONFIG: Record<
  ProjectStatus,
  { label: string; icon: typeof CheckCircle2; className: string; barClassName: string }
> = {
  verified: {
    label: "Verified",
    icon: CheckCircle2,
    className: "bg-accent/10 border-accent/20 text-accent",
    barClassName: "bg-accent",
  },
  "in-review": {
    label: "In Review",
    icon: Clock,
    className: "bg-secondary/10 border-secondary/20 text-secondary-foreground",
    barClassName: "bg-secondary",
  },
  processing: {
    label: "AI Processing",
    icon: Sparkles,
    className: "bg-primary/10 border-primary/20 text-primary",
    barClassName: "bg-primary",
  },
};

export default function DashboardPage() {
  return (
    <AppShell>
      <div className="max-w-[1600px] mx-auto space-y-8">
        {/* Page header */}
        <div className="flex justify-between items-end flex-wrap gap-4">
          <div>
            <h2 className="text-4xl font-bold text-foreground mb-2">
              Dashboard
            </h2>
            <p className="text-lg text-muted-foreground">
              Real-time overview of your manuscript integrity and AI analysis
              metrics.
            </p>
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              className="h-12 px-6 gap-2 border-border text-primary hover:bg-muted"
            >
              <Download className="h-4 w-4" />
              Export Data
            </Button>
            <Button className="h-12 px-6 gap-2 bg-primary hover:bg-primary/90 text-primary-foreground">
              <Plus className="h-4 w-4" />
              New Analysis
            </Button>
          </div>
        </div>

        {/* Stat cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {STATS.map(({ label, value, suffix, icon: Icon, trend, trendType }) => (
            <div
              key={label}
              className="bg-card/70 backdrop-blur-xl border border-border rounded-2xl p-6 flex flex-col justify-between hover:-translate-y-1 hover:border-primary/50 transition-transform duration-300 shadow-lg"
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
                    <span className="text-xl text-muted-foreground">
                      {suffix}
                    </span>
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
                      vs last month
                    </span>
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Recent projects table */}
        <div className="bg-card/70 backdrop-blur-xl border border-border rounded-2xl shadow-xl overflow-hidden">
          <div className="p-6 border-b border-border flex justify-between items-center bg-card/50">
            <div>
              <h3 className="text-lg font-semibold text-foreground">
                Recent Projects Analysis
              </h3>
              <p className="text-sm text-muted-foreground mt-1">
                Live feed of document verification pipelines.
              </p>
            </div>
            <button className="text-primary hover:text-accent text-sm font-semibold flex items-center gap-2 transition-colors">
              View All Projects
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>

          <div className="w-full overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-border bg-muted/30">
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap">
                    Project Name
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap">
                    Status
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-right">
                    Uploaded Versions
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-right">
                    AI Score
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-right">
                    Last Updated
                  </th>
                  <th className="p-6 py-4 text-xs uppercase tracking-wider text-muted-foreground whitespace-nowrap text-center">
                    Action
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/50">
                {PROJECTS.map((project) => {
                  const ProjectIcon = project.icon;
                  const status = STATUS_CONFIG[project.status];
                  const StatusIcon = status.icon;
                  const isProcessing = project.status === "processing";

                  return (
                    <tr
                      key={project.id}
                      className="hover:bg-muted/40 transition-colors group"
                    >
                      <td className="p-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded bg-muted border border-border flex items-center justify-center text-primary">
                            <ProjectIcon className="h-5 w-5" />
                          </div>
                          <div>
                            <div className="text-foreground font-semibold">
                              {project.name}
                            </div>
                            <div className="text-sm text-muted-foreground mt-0.5">
                              ID: {project.id}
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
                      <td className="p-6 py-4 text-right font-mono text-foreground">
                        {project.versions}
                      </td>
                      <td className="p-6 py-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <span
                            className={cn(
                              "font-mono text-foreground",
                              isProcessing && "text-muted-foreground animate-pulse"
                            )}
                          >
                            {project.score ?? "--"}
                          </span>
                          <div className="w-16 h-1.5 bg-muted rounded-full overflow-hidden relative">
                            <div
                              className={cn(
                                "h-full",
                                status.barClassName,
                                isProcessing && "w-1/3 absolute left-0 animate-pulse"
                              )}
                              style={
                                !isProcessing
                                  ? { width: `${project.score ?? 0}%` }
                                  : undefined
                              }
                            />
                          </div>
                        </div>
                      </td>
                      <td className="p-6 py-4 text-right font-mono text-muted-foreground">
                        {project.updated}
                      </td>
                      <td className="p-6 py-4 text-center">
                        <button className="text-muted-foreground hover:text-primary transition-colors p-2 rounded-full hover:bg-muted">
                          <MoreVertical className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="p-4 border-t border-border bg-card/30 flex justify-between items-center">
            <span className="text-sm text-muted-foreground">
              Showing {PROJECTS.length} of 128 projects
            </span>
            <div className="flex gap-2">
              <button
                disabled
                className="w-8 h-8 rounded border border-border flex items-center justify-center text-muted-foreground disabled:opacity-50"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <button className="w-8 h-8 rounded border border-border flex items-center justify-center text-muted-foreground hover:text-primary hover:border-primary transition-colors">
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}