"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useTheme, ThemeProvider } from "@/components/theme-provider";
import {
  LayoutDashboard,
  FolderOpen,
  UploadCloud,
  History,
  GitCompare,
  ShieldCheck,
  Settings,
  Search,
  Bell,
  LogOut,
  User,
  Brain,
  Bot,
  Sun,
  Moon,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { getSession, logoutUser, UserSession } from "@/lib/auth";
import { AIAssistantWidget } from "@/components/ai-assistant-widget";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/projects", label: "Projects", icon: FolderOpen },
  { href: "/upload", label: "Upload", icon: UploadCloud },
  { href: "/ai-analysis", label: "AI Analysis", icon: Brain },
  { href: "/ai-assistant", label: "AI Assistant", icon: Bot },
  { href: "/timeline", label: "Timeline", icon: History },
  { href: "/comparison", label: "Comparison", icon: GitCompare },
  { href: "/trust-report", label: "Trust Report", icon: ShieldCheck },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const [session, setSession] = useState<UserSession | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/projects?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  useEffect(() => {
    setMounted(true);
    const s = getSession();
    setSession(s);
  }, []);

  const getInitials = (email?: string, name?: string) => {
    if (name) {
      const parts = name.trim().split(" ");
      if (parts.length >= 2) return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
      return name.slice(0, 2).toUpperCase();
    }
    if (email) {
      return email.slice(0, 2).toUpperCase();
    }
    return "MT";
  };

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Sidebar */}
      <nav className="fixed left-0 top-0 h-full w-[280px] bg-background border-r border-border flex flex-col gap-4 py-6 z-50">
        {/* Brand */}
        <div className="px-6 mb-8 flex flex-col gap-2">
          <Link href="/dashboard" className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-lg bg-primary/20 flex items-center justify-center border border-primary/30">
              <ShieldCheck className="h-5 w-5 text-primary" />
            </div>
            <h1 className="text-xl font-bold text-primary">ManuscriptTrust</h1>
          </Link>
          <p className="text-xs text-muted-foreground">AI Integrity Suite</p>
        </div>

        {/* Nav links */}
        <div className="flex flex-col w-full flex-1">
          {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
            const isActive = pathname === href;
            return (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex items-center gap-4 px-6 py-3 transition-all active:scale-95",
                  isActive
                    ? "text-primary font-bold border-r-2 border-primary bg-muted/50"
                    : "text-muted-foreground hover:bg-muted transition-colors"
                )}
              >
                <Icon className="h-5 w-5" />
                <span className="text-xs font-semibold uppercase tracking-wider">
                  {label}
                </span>
              </Link>
            );
          })}

          {/* Settings pinned to bottom */}
          <Link
            href="/settings"
            className={cn(
              "flex items-center gap-4 px-6 py-3 mt-auto transition-all active:scale-95",
              pathname === "/settings"
                ? "text-primary font-bold border-r-2 border-primary bg-muted/50"
                : "text-muted-foreground hover:bg-muted transition-colors"
            )}
          >
            <Settings className="h-5 w-5" />
            <span className="text-xs font-semibold uppercase tracking-wider">
              Settings
            </span>
          </Link>
        </div>
      </nav>

      {/* Top bar */}
      <header className="fixed top-0 right-0 w-[calc(100%-280px)] h-12 bg-background/90 backdrop-blur-xl border-b border-border flex justify-between items-center px-4 z-40">
        <div className="flex items-center w-1/3">
          <form onSubmit={handleSearchSubmit} className="relative w-full max-w-md flex items-center bg-muted h-8 rounded-lg px-3 border border-border focus-within:ring-2 focus-within:ring-primary transition-all">
            <Search className="h-4 w-4 text-muted-foreground mr-2 shrink-0" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search projects or versions (press Enter)..."
              className="bg-transparent border-none outline-none w-full text-sm text-foreground placeholder:text-muted-foreground p-0 h-full focus:ring-0"
            />
          </form>
        </div>

        <div className="flex-1 text-center hidden md:block">
          <span className="text-xs font-bold text-muted-foreground opacity-50 uppercase tracking-widest">
            Workspace
          </span>
        </div>

        <div className="flex items-center gap-3">
          {/* Dark / Light mode toggle */}
          {mounted && (
            <button
              id="theme-toggle-btn"
              onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
              title={theme === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode"}
              className="relative text-muted-foreground hover:text-primary transition-all hover:bg-muted p-1.5 rounded-full flex items-center justify-center group"
            >
              <span className="sr-only">Toggle theme</span>
              {theme === "dark" ? (
                <Sun className="h-4 w-4 transition-transform group-hover:rotate-12 group-hover:scale-110" />
              ) : (
                <Moon className="h-4 w-4 transition-transform group-hover:-rotate-12 group-hover:scale-110" />
              )}
            </button>
          )}

          <button className="text-muted-foreground hover:text-primary transition-colors hover:bg-muted p-1.5 rounded-full flex items-center justify-center">
            <Bell className="h-4 w-4" />
          </button>

          {/* User profile dropdown info */}
          <div className="flex items-center gap-2 border-l border-border pl-3">
            <div className="h-7 w-7 rounded-full bg-primary/20 flex items-center justify-center text-primary text-xs font-bold border border-primary/30">
              {getInitials(session?.email, session?.name)}
            </div>
            <div className="hidden lg:flex flex-col text-left">
              <span className="text-xs font-semibold text-foreground truncate max-w-[140px]">
                {session?.email || "Guest Editor"}
              </span>
              <span className="text-[10px] text-muted-foreground capitalize">
                {session?.role || "Editor"}
              </span>
            </div>

            <button
              onClick={logoutUser}
              title="Log out"
              className="ml-1 p-1 text-muted-foreground hover:text-destructive hover:bg-destructive/10 rounded-md transition-all"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="ml-[280px] mt-12 p-6 max-w-[1600px] mx-auto min-h-[calc(100vh-3rem)]">
        {children}
      </main>

      {/* Global Floating AI Assistant Widget */}
      <AIAssistantWidget />
    </div>
  );
}