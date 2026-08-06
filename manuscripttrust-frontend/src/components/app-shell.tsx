"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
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
} from "lucide-react";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/projects", label: "Projects", icon: FolderOpen },
  { href: "/upload", label: "Upload", icon: UploadCloud },
  { href: "/timeline", label: "Timeline", icon: History },
  { href: "/comparison", label: "Comparison", icon: GitCompare },
  { href: "/trust-report", label: "Trust Report", icon: ShieldCheck },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Sidebar */}
      <nav className="fixed left-0 top-0 h-full w-[280px] bg-background border-r border-border flex flex-col gap-4 py-6 z-50">
        {/* Brand */}
        <div className="px-6 mb-8 flex flex-col gap-2">
          <h1 className="text-2xl font-bold text-primary">ManuscriptTrust</h1>
          <p className="text-sm text-muted-foreground">AI Integrity Suite</p>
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
          <div className="relative w-full max-w-md flex items-center bg-muted h-8 rounded-lg px-3 border border-border focus-within:ring-2 focus-within:ring-primary transition-all">
            <Search className="h-4 w-4 text-muted-foreground mr-2 shrink-0" />
            <input
              type="text"
              placeholder="Search projects or versions..."
              className="bg-transparent border-none outline-none w-full text-sm text-foreground placeholder:text-muted-foreground p-0 h-full focus:ring-0"
            />
          </div>
        </div>

        <div className="flex-1 text-center hidden md:block">
          <span className="text-xs font-bold text-muted-foreground opacity-50 uppercase tracking-widest">
            Workspace
          </span>
        </div>

        <div className="flex items-center gap-4">
          <button className="text-muted-foreground hover:text-primary transition-colors hover:bg-muted p-1 rounded-full flex items-center justify-center">
            <Bell className="h-5 w-5" />
          </button>
          <div className="h-8 w-8 rounded-full bg-primary/20 flex items-center justify-center text-primary text-xs font-semibold border border-border cursor-pointer hover:border-primary transition-colors">
            JD
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="ml-[280px] mt-12 p-6 max-w-[1600px] mx-auto min-h-[calc(100vh-3rem)]">
        {children}
      </main>
    </div>
  );
}