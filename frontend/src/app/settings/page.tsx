"use client";

import { useState } from "react";
import {
  User,
  Bell,
  Shield,
  Palette,
  Key,
  Building2,
  Save,
  CheckCircle2,
  ChevronRight,
  Moon,
  Sun,
  Monitor,
  Eye,
  EyeOff,
  Database,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { getSession } from "@/lib/auth";
import { cn } from "@/lib/utils";
import {
  SEED_ORGANIZATION,
  SEED_USERS,
  SEED_ROLES,
  SEED_SYSTEM_SETTINGS,
} from "@/lib/db";

type TabId = "profile" | "notifications" | "security" | "appearance" | "organization";

const TABS: { id: TabId; label: string; icon: typeof User }[] = [
  { id: "profile", label: "Profile", icon: User },
  { id: "notifications", label: "Notifications", icon: Bell },
  { id: "security", label: "Security", icon: Shield },
  { id: "appearance", label: "Appearance", icon: Palette },
  { id: "organization", label: "Organization", icon: Building2 },
];

export default function SettingsPage() {
  const session = typeof window !== "undefined" ? getSession() : null;
  const [activeTab, setActiveTab] = useState<TabId>("profile");
  const [saved, setSaved] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light" | "system">("dark");

  const currentUser = SEED_USERS.find((u) => u.email === session?.email) || SEED_USERS[0];
  const userRole = SEED_ROLES.find((r) => r.id === currentUser.role_id) || SEED_ROLES[0];

  // Profile form state
  const [name, setName] = useState(currentUser.name);
  const [email, setEmail] = useState(currentUser.email);
  const [bio, setBio] = useState("AI manuscript integrity specialist at ManuscriptTrust.");

  // Notification settings
  const [notifyEmail, setNotifyEmail] = useState(true);
  const [notifyAnalysis, setNotifyAnalysis] = useState(true);
  const [notifyReview, setNotifyReview] = useState(false);
  const [notifyBilling, setNotifyBilling] = useState(true);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
  };

  return (
    <AppShell>
      <div className="max-w-5xl mx-auto space-y-6 animate-fade-in">
        {/* Header */}
        <div className="flex justify-between items-center flex-wrap gap-4 animate-slide-up">
          <div>
            <div className="flex items-center gap-2 text-primary text-xs font-semibold uppercase tracking-wider mb-1">
              <Database className="h-4 w-4" /> PostgreSQL Tables: <code className="font-mono bg-muted px-1.5 py-0.5 rounded">users</code>, <code className="font-mono bg-muted px-1.5 py-0.5 rounded">organizations</code>, <code className="font-mono bg-muted px-1.5 py-0.5 rounded">system_settings</code>
            </div>
            <h2 className="text-3xl font-bold text-foreground">Settings &amp; System Configuration</h2>
            <p className="text-muted-foreground mt-1">
              Manage your account, organization details, and PostgreSQL system settings.
            </p>
          </div>
          <button
            onClick={handleSave}
            className={cn(
              "h-11 px-6 rounded-lg text-sm font-semibold flex items-center gap-2 transition-all",
              saved
                ? "bg-accent/20 text-accent border border-accent/30"
                : "bg-primary text-primary-foreground hover:bg-primary/90"
            )}
          >
            {saved ? (
              <>
                <CheckCircle2 className="h-4 w-4" />
                Saved to SQL!
              </>
            ) : (
              <>
                <Save className="h-4 w-4" />
                Save Changes
              </>
            )}
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-[220px_1fr] gap-6">
          {/* Sidebar tabs */}
          <nav className="flex flex-col gap-1">
            {TABS.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setActiveTab(id)}
                className={cn(
                  "flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-semibold transition-all w-full text-left cursor-pointer",
                  activeTab === id
                    ? "bg-primary/10 text-primary border border-primary/20"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                )}
              >
                <Icon className="h-4 w-4 shrink-0" />
                {label}
                {activeTab === id && <ChevronRight className="h-4 w-4 ml-auto" />}
              </button>
            ))}
          </nav>

          {/* Content panel */}
          <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6 space-y-6 animate-slide-up stagger-1 shadow-xl">
            {/* PROFILE TAB */}
            {activeTab === "profile" && (
              <>
                <h3 className="text-lg font-semibold text-foreground border-b border-border pb-4">
                  Profile Information (SQL <code className="font-mono text-primary">users</code>)
                </h3>
                <div className="flex items-center gap-4 mb-6">
                  <div className="w-16 h-16 rounded-full bg-primary/20 border-2 border-primary/30 flex items-center justify-center text-xl font-bold text-primary">
                    {(name || email || "MT").slice(0, 2).toUpperCase()}
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-foreground">{name}</p>
                    <p className="text-xs text-muted-foreground font-mono">User UUID: {currentUser.id}</p>
                  </div>
                </div>
                <div className="space-y-4">
                  <div>
                    <label className="text-sm font-semibold text-foreground mb-1.5 block">
                      Full Name
                    </label>
                    <input
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      className="w-full h-11 px-4 rounded-lg bg-muted border border-border text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary transition-all"
                    />
                  </div>
                  <div>
                    <label className="text-sm font-semibold text-foreground mb-1.5 block">
                      Email Address
                    </label>
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className="w-full h-11 px-4 rounded-lg bg-muted border border-border text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary transition-all"
                    />
                  </div>
                  <div>
                    <label className="text-sm font-semibold text-foreground mb-1.5 block">
                      Bio
                    </label>
                    <textarea
                      value={bio}
                      onChange={(e) => setBio(e.target.value)}
                      rows={3}
                      className="w-full px-4 py-3 rounded-lg bg-muted border border-border text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary transition-all resize-none"
                    />
                  </div>
                  <div>
                    <label className="text-sm font-semibold text-foreground mb-1.5 block">
                      Role (SQL <code className="font-mono text-primary">roles</code>)
                    </label>
                    <div className="px-4 py-3 bg-muted rounded-lg border border-border text-sm font-semibold text-primary">
                      {userRole.role_name} — {userRole.description}
                    </div>
                  </div>
                </div>
              </>
            )}

            {/* NOTIFICATIONS TAB */}
            {activeTab === "notifications" && (
              <>
                <h3 className="text-lg font-semibold text-foreground border-b border-border pb-4">
                  Notification Preferences
                </h3>
                <div className="space-y-4">
                  {[
                    { label: "Email Notifications", desc: "Receive updates via email", val: notifyEmail, set: setNotifyEmail },
                    { label: "Analysis Complete Alerts", desc: "Notify when AI analysis finishes", val: notifyAnalysis, set: setNotifyAnalysis },
                    { label: "Review Queue Alerts", desc: "Alerts when items enter review queue", val: notifyReview, set: setNotifyReview },
                    { label: "Billing Alerts", desc: "Payment and subscription notifications", val: notifyBilling, set: setNotifyBilling },
                  ].map(({ label, desc, val, set }) => (
                    <div key={label} className="flex items-center justify-between p-4 rounded-lg bg-muted/40 border border-border">
                      <div>
                        <p className="text-sm font-semibold text-foreground">{label}</p>
                        <p className="text-xs text-muted-foreground mt-0.5">{desc}</p>
                      </div>
                      <button
                        onClick={() => set(!val)}
                        className={cn(
                          "w-11 h-6 rounded-full transition-all relative cursor-pointer",
                          val ? "bg-primary" : "bg-muted border border-border"
                        )}
                      >
                        <span
                          className={cn(
                            "absolute top-0.5 w-5 h-5 rounded-full bg-white shadow transition-all",
                            val ? "right-0.5" : "left-0.5"
                          )}
                        />
                      </button>
                    </div>
                  ))}
                </div>
              </>
            )}

            {/* SECURITY TAB */}
            {activeTab === "security" && (
              <>
                <h3 className="text-lg font-semibold text-foreground border-b border-border pb-4">
                  Security &amp; Argon2 Password Hash
                </h3>
                <div className="space-y-4">
                  <div>
                    <label className="text-sm font-semibold text-foreground mb-1.5 block">
                      Current Password
                    </label>
                    <div className="relative">
                      <input
                        type={showPassword ? "text" : "password"}
                        className="w-full h-11 px-4 pr-11 rounded-lg bg-muted border border-border text-foreground text-sm focus:outline-none focus:ring-2 focus:ring-primary"
                        defaultValue="password123"
                      />
                      <button
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                      >
                        {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-semibold text-foreground mb-1.5 block">
                      Argon2 Hash (SQL <code className="font-mono text-primary">users.password_hash</code>)
                    </label>
                    <input
                      type="text"
                      disabled
                      value={currentUser.password_hash}
                      className="w-full h-11 px-4 rounded-lg bg-muted/60 border border-border text-muted-foreground text-xs font-mono"
                    />
                  </div>
                </div>
              </>
            )}

            {/* APPEARANCE TAB */}
            {activeTab === "appearance" && (
              <>
                <h3 className="text-lg font-semibold text-foreground border-b border-border pb-4">
                  Appearance &amp; System Settings
                </h3>
                <div className="space-y-4">
                  <div>
                    <p className="text-sm font-semibold text-foreground mb-3">Theme</p>
                    <div className="grid grid-cols-3 gap-3">
                      {[
                        { id: "dark" as const, label: "Dark", icon: Moon },
                        { id: "light" as const, label: "Light", icon: Sun },
                        { id: "system" as const, label: "System", icon: Monitor },
                      ].map(({ id, label, icon: Icon }) => (
                        <button
                          key={id}
                          onClick={() => setTheme(id)}
                          className={cn(
                            "flex flex-col items-center gap-2 p-4 rounded-lg border transition-all text-sm font-semibold cursor-pointer",
                            theme === id
                              ? "bg-primary/10 border-primary/40 text-primary"
                              : "bg-muted border-border text-muted-foreground hover:text-foreground hover:border-border/80"
                          )}
                        >
                          <Icon className="h-5 w-5" />
                          {label}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="p-4 rounded-lg bg-muted/40 border border-border space-y-2">
                    <p className="text-sm font-semibold text-foreground">PostgreSQL System Settings Table Records</p>
                    <div className="space-y-1.5 text-xs font-mono">
                      {SEED_SYSTEM_SETTINGS.map((s) => (
                        <div key={s.id} className="flex justify-between py-1 border-b border-border/50 last:border-0">
                          <span className="text-muted-foreground">{s.setting_key}:</span>
                          <span className="text-primary font-bold">{s.setting_value}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </>
            )}

            {/* ORGANIZATION TAB */}
            {activeTab === "organization" && (
              <>
                <h3 className="text-lg font-semibold text-foreground border-b border-border pb-4">
                  Organization (SQL <code className="font-mono text-primary">organizations</code>)
                </h3>
                <div className="space-y-4">
                  <div className="flex items-center gap-4 p-4 rounded-lg bg-muted/40 border border-border">
                    <div className="w-12 h-12 rounded-lg bg-primary/20 border border-primary/30 flex items-center justify-center">
                      <Building2 className="h-6 w-6 text-primary" />
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-foreground">{SEED_ORGANIZATION.name}</p>
                      <p className="text-xs text-muted-foreground">UUID: {SEED_ORGANIZATION.id} • Plan: {SEED_ORGANIZATION.plan}</p>
                    </div>
                  </div>
                  <div className="pt-2 border-t border-border">
                    <p className="text-sm font-semibold text-foreground mb-3">Organization Users (SQL <code className="font-mono text-primary">users</code>)</p>
                    {SEED_USERS.map((member) => (
                      <div key={member.id} className="flex items-center gap-3 py-3 border-b border-border/50 last:border-0">
                        <div className="w-8 h-8 rounded-full bg-primary/20 border border-primary/30 flex items-center justify-center text-xs font-bold text-primary">
                          {member.name.split(" ").map((n) => n[0]).join("")}
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-semibold text-foreground truncate">{member.name}</p>
                          <p className="text-xs text-muted-foreground truncate">{member.email}</p>
                        </div>
                        <span className="text-xs font-semibold text-muted-foreground capitalize bg-muted px-2 py-1 rounded border border-border">
                          {member.id === currentUser.id ? "Owner (Admin)" : "Member"}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
