"use client";

import { useState } from "react";
import { X, Plus, Trash2 } from "lucide-react";
import { cn } from "@/lib/utils";

type Role = "admin" | "editor" | "reviewer" | "viewer";

type TeamRow = {
  id: string;
  email: string;
  role: Role;
};

export type CreateProjectPayload = {
  name: string;
  description: string;
  team: TeamRow[];
};

type CreateProjectModalProps = {
  open: boolean;
  onClose: () => void;
  onCreate?: (payload: CreateProjectPayload) => void;
};

const ROLE_OPTIONS: { value: Role; label: string }[] = [
  { value: "admin", label: "Admin" },
  { value: "editor", label: "Editor" },
  { value: "reviewer", label: "Reviewer" },
  { value: "viewer", label: "Viewer" },
];

function makeId() {
  return Math.random().toString(36).slice(2, 10);
}

const EMPTY_ROW = (): TeamRow => ({ id: makeId(), email: "", role: "editor" });

export function CreateProjectModal({ open, onClose, onCreate }: CreateProjectModalProps) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [team, setTeam] = useState<TeamRow[]>([EMPTY_ROW()]);

  if (!open) return null;

  const updateRow = (id: string, patch: Partial<TeamRow>) => {
    setTeam((prev) => prev.map((row) => (row.id === id ? { ...row, ...patch } : row)));
  };

  const removeRow = (id: string) => {
    setTeam((prev) => (prev.length > 1 ? prev.filter((row) => row.id !== id) : prev));
  };

  const addRow = () => {
    setTeam((prev) => [...prev, EMPTY_ROW()]);
  };

  const reset = () => {
    setName("");
    setDescription("");
    setTeam([EMPTY_ROW()]);
  };

  const handleClose = () => {
    reset();
    onClose();
  };

  const handleCreate = () => {
    if (!name.trim()) return;
    onCreate?.({
      name: name.trim(),
      description: description.trim(),
      team: team.filter((row) => row.email.trim()),
    });
    reset();
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/70 backdrop-blur-sm">
      <div className="w-full max-w-[800px] max-h-[90vh] overflow-y-auto bg-card/95 backdrop-blur-xl border border-border rounded-2xl shadow-2xl p-8 flex flex-col gap-6">
        {/* Header */}
        <div className="flex justify-between items-center border-b border-border/60 pb-4">
          <h2 className="text-2xl font-semibold text-foreground">Create New Project</h2>
          <button
            onClick={handleClose}
            className="text-muted-foreground hover:text-foreground transition-colors"
            aria-label="Close"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Form */}
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <label htmlFor="projectName" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
              Project Name
            </label>
            <input
              id="projectName"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Enter project name..."
              className="h-12 rounded-lg bg-background border border-border text-foreground px-4 text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-shadow"
            />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="projectDesc" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
              Description
            </label>
            <textarea
              id="projectDesc"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Briefly describe the project's purpose..."
              rows={3}
              className="rounded-lg bg-background border border-border text-foreground p-4 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-shadow"
            />
          </div>

          {/* Role assignment */}
          <div className="flex flex-col gap-2 pt-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
                Role Assignment
              </span>
              <button
                onClick={addRow}
                className="text-xs font-semibold text-secondary hover:text-secondary/80 transition-colors flex items-center gap-1"
              >
                <Plus className="h-3.5 w-3.5" />
                Add Member
              </button>
            </div>

            <div className="flex flex-col gap-3 p-4 rounded-lg bg-muted/30 border border-border/60">
              {team.map((row) => (
                <div key={row.id} className="flex gap-3 items-center">
                  <input
                    type="email"
                    value={row.email}
                    onChange={(e) => updateRow(row.id, { email: e.target.value })}
                    placeholder="email@organization.com"
                    className="flex-1 h-10 rounded-lg bg-background border border-border text-foreground px-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-shadow"
                  />
                  <select
                    value={row.role}
                    onChange={(e) => updateRow(row.id, { role: e.target.value as Role })}
                    className="w-[160px] h-10 rounded-lg bg-background border border-border text-foreground px-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-shadow appearance-none cursor-pointer"
                  >
                    {ROLE_OPTIONS.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                  <button
                    onClick={() => removeRow(row.id)}
                    disabled={team.length === 1}
                    className={cn(
                      "p-2 transition-colors shrink-0",
                      team.length === 1
                        ? "text-muted-foreground/30 cursor-not-allowed"
                        : "text-muted-foreground hover:text-destructive"
                    )}
                    aria-label="Remove member"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex justify-end gap-3 pt-4 mt-2 border-t border-border/60">
          <button
            onClick={handleClose}
            className="h-12 px-6 rounded-lg text-sm font-semibold text-foreground border border-border hover:bg-muted/50 transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleCreate}
            disabled={!name.trim()}
            className="h-12 px-6 rounded-lg text-sm font-semibold text-primary-foreground bg-primary hover:bg-primary/90 transition-colors shadow-lg shadow-primary/20 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Create Project
          </button>
        </div>
      </div>
    </div>
  );
}
