"use client";

import { useCallback, useRef, useState } from "react";
import {
  UploadCloud,
  FileText,
  FileType,
  GripVertical,
  X,
  CheckCircle2,
  Trash2,
  FileEdit,
  FilePlus2,
  Sparkles,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";

type ManuscriptFile = {
  id: string;
  name: string;
  ext: string;
  progress: number;
  status: "uploading" | "completed";
};

const ACCEPTED_EXTENSIONS = ["docx", "pdf", "epub", "indd"];

function extOf(filename: string) {
  return filename.split(".").pop()?.toLowerCase() ?? "";
}

function iconFor(ext: string) {
  return ext === "pdf" ? FileType : FileText;
}

export default function UploadPage() {
  const [files, setFiles] = useState<ManuscriptFile[]>([]);
  const [correctionsFile, setCorrectionsFile] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const [dragIndex, setDragIndex] = useState<number | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const correctionsInputRef = useRef<HTMLInputElement>(null);

  const simulateUpload = (id: string) => {
    const interval = setInterval(() => {
      setFiles((prev) =>
        prev.map((f) => {
          if (f.id !== id || f.status === "completed") return f;
          const next = Math.min(f.progress + Math.random() * 25, 100);
          return {
            ...f,
            progress: next,
            status: next >= 100 ? "completed" : "uploading",
          };
        })
      );
    }, 400);

    // stop polling once complete (interval clears itself via closure check)
    setTimeout(() => clearInterval(interval), 4000);
  };

  const addFiles = useCallback((fileList: FileList | File[]) => {
    const incoming = Array.from(fileList).filter((f) =>
      ACCEPTED_EXTENSIONS.includes(extOf(f.name))
    );

    if (incoming.length === 0) return;

    const newEntries: ManuscriptFile[] = incoming.map((f) => ({
      id: `${f.name}-${f.size}-${Date.now()}-${Math.random()}`,
      name: f.name,
      ext: extOf(f.name),
      progress: 0,
      status: "uploading",
    }));

    setFiles((prev) => [...prev, ...newEntries]);
    newEntries.forEach((entry) => simulateUpload(entry.id));
  }, []);

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files?.length) {
      addFiles(e.dataTransfer.files);
    }
  };

  const handleBrowseChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.length) {
      addFiles(e.target.files);
      e.target.value = "";
    }
  };

  const removeFile = (id: string) => {
    setFiles((prev) => prev.filter((f) => f.id !== id));
  };

  // --- Reordering (native HTML5 drag) ---
  const handleRowDragStart = (index: number) => setDragIndex(index);

  const handleRowDragOver = (
    e: React.DragEvent<HTMLDivElement>,
    index: number
  ) => {
    e.preventDefault();
    if (dragIndex === null || dragIndex === index) return;
    setFiles((prev) => {
      const updated = [...prev];
      const [moved] = updated.splice(dragIndex, 1);
      updated.splice(index, 0, moved);
      return updated;
    });
    setDragIndex(index);
  };

  const handleRowDragEnd = () => setDragIndex(null);

  const handleCorrectionsChange = (
    e: React.ChangeEvent<HTMLInputElement>
  ) => {
    if (e.target.files?.[0]) {
      setCorrectionsFile(e.target.files[0]);
      e.target.value = "";
    }
  };

  const canAnalyze =
    files.length > 0 && files.every((f) => f.status === "completed");

  return (
    <AppShell>
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Header */}
        <div>
          <h2 className="text-3xl font-bold text-foreground">
            Upload Manuscript Versions
          </h2>
          <p className="text-muted-foreground mt-2">
            Securely upload and sequence your document iterations for AI
            trust analysis.
          </p>
        </div>

        {/* Drag & Drop Zone */}
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragOver(true);
          }}
          onDragLeave={() => setIsDragOver(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={cn(
            "rounded-2xl border-2 border-dashed p-12 flex flex-col items-center justify-center text-center cursor-pointer relative overflow-hidden transition-colors duration-300",
            "bg-card/90 backdrop-blur-xl",
            isDragOver ? "border-accent" : "border-border hover:border-accent/50"
          )}
        >
          <div className="w-20 h-20 rounded-full bg-muted/50 flex items-center justify-center mb-6">
            <UploadCloud className="h-9 w-9 text-accent" />
          </div>
          <h3 className="text-lg font-semibold text-foreground mb-2">
            Drag &amp; drop files here or click to browse
          </h3>
          <p className="text-sm text-muted-foreground mb-6">
            Support for high-fidelity structural analysis
          </p>
          <div className="flex gap-3 mt-2">
            {ACCEPTED_EXTENSIONS.map((ext) => (
              <span
                key={ext}
                className="px-3 py-1 rounded-md bg-muted text-xs uppercase tracking-wider text-muted-foreground border border-border/30"
              >
                {ext}
              </span>
            ))}
          </div>
          <input
            ref={fileInputRef}
            type="file"
            multiple
            className="hidden"
            accept=".docx,.pdf,.epub,.indd"
            onChange={handleBrowseChange}
          />
        </div>

        {/* Split layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Version ordering */}
          <div className="lg:col-span-2 space-y-4">
            <h3 className="text-lg font-semibold text-foreground">
              Version Ordering
            </h3>
            <p className="text-sm text-muted-foreground mb-2">
              Drag to reorder. The system analyzes chronological evolution.
            </p>

            {files.length === 0 ? (
              <p className="text-sm text-muted-foreground italic py-6">
                No files uploaded yet.
              </p>
            ) : (
              <div className="space-y-3">
                {files.map((file, index) => {
                  const Icon = iconFor(file.ext);
                  const isCompleted = file.status === "completed";
                  return (
                    <div
                      key={file.id}
                      draggable
                      onDragStart={() => handleRowDragStart(index)}
                      onDragOver={(e) => handleRowDragOver(e, index)}
                      onDragEnd={handleRowDragEnd}
                      className={cn(
                        "bg-card border border-border rounded-lg p-4 flex items-center gap-4 group transition-colors",
                        isCompleted && "border-accent/20"
                      )}
                    >
                      <button className="text-muted-foreground cursor-grab hover:text-foreground">
                        <GripVertical className="h-5 w-5" />
                      </button>

                      <div
                        className={cn(
                          "w-10 h-10 rounded flex items-center justify-center shrink-0 border",
                          isCompleted
                            ? "bg-accent/10 text-accent border-accent/20"
                            : "bg-primary/10 text-primary border-primary/20"
                        )}
                      >
                        <Icon className="h-5 w-5" />
                      </div>

                      <div className="flex-1 min-w-0">
                        <div className="flex justify-between items-center mb-2 gap-3">
                          <div className="flex items-center gap-3 truncate">
                            <span className="text-xs font-semibold px-2 py-0.5 rounded bg-muted text-muted-foreground">
                              V{index + 1}
                            </span>
                            <span className="text-foreground truncate">
                              {file.name}
                            </span>
                          </div>

                          {isCompleted ? (
                            <div className="flex items-center gap-1.5 text-accent px-3 py-1 rounded bg-accent/10 border border-accent/20 shrink-0">
                              <CheckCircle2 className="h-3.5 w-3.5" />
                              <span className="text-xs font-semibold">
                                Completed
                              </span>
                            </div>
                          ) : (
                            <span className="text-xs font-mono text-primary shrink-0">
                              Uploading... {Math.round(file.progress)}%
                            </span>
                          )}
                        </div>

                        {!isCompleted && (
                          <div className="h-1.5 w-full bg-muted rounded-full overflow-hidden">
                            <div
                              className="h-full bg-primary rounded-full transition-all duration-300"
                              style={{ width: `${file.progress}%` }}
                            />
                          </div>
                        )}
                      </div>

                      <button
                        onClick={() => removeFile(file.id)}
                        className={cn(
                          "text-muted-foreground hover:text-destructive transition-colors p-2 shrink-0",
                          isCompleted && "opacity-0 group-hover:opacity-100"
                        )}
                      >
                        {isCompleted ? (
                          <Trash2 className="h-4 w-4" />
                        ) : (
                          <X className="h-4 w-4" />
                        )}
                      </button>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Right column */}
          <div className="space-y-8">
            {/* Corrections upload */}
            <div className="bg-card border border-border rounded-lg p-6 space-y-4">
              <div className="flex items-center gap-2">
                <FileEdit className="h-5 w-5 text-primary" />
                <h3 className="font-semibold text-foreground">
                  Upload Corrections
                </h3>
              </div>
              <p className="text-sm text-muted-foreground">
                Attach supplementary errata or manual correction logs.
              </p>
              <div
                onClick={() => correctionsInputRef.current?.click()}
                className="border border-dashed border-border rounded-lg p-4 h-32 flex flex-col items-center justify-center text-center cursor-pointer hover:border-accent/50 transition-colors relative"
              >
                <FilePlus2 className="h-5 w-5 text-muted-foreground mb-2" />
                <span className="text-xs font-semibold text-muted-foreground truncate max-w-full px-2">
                  {correctionsFile ? correctionsFile.name : "Browse Errata"}
                </span>
                <input
                  ref={correctionsInputRef}
                  type="file"
                  className="hidden"
                  onChange={handleCorrectionsChange}
                />
              </div>
            </div>

            {/* Final action */}
            <div className="flex justify-end pt-2">
              <Button
                disabled={!canAnalyze}
                className="w-full lg:w-auto h-12 px-8 rounded-[10px] bg-primary hover:bg-primary/90 text-primary-foreground font-semibold gap-2 disabled:opacity-40"
              >
                <Sparkles className="h-4 w-4" />
                Analyze Versions
              </Button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}