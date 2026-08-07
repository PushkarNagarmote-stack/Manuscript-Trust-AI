"use client";

import { useCallback, useRef, useState } from "react";
import { useRouter } from "next/navigation";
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
  AlertCircle,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { saveAIAnalysisResult, clearAIAnalysisResult } from "@/lib/db";

type ManuscriptFile = {
  id: string;
  name: string;
  ext: string;
  progress: number;
  status: "uploading" | "completed";
  rawFile: File;
};

type AnalysisStage =
  | "idle"
  | "uploading"
  | "parsing"
  | "comparing"
  | "generating"
  | "done"
  | "error";

const STAGE_LABELS: Record<AnalysisStage, string> = {
  idle: "Analyze Versions",
  uploading: "Uploading files…",
  parsing: "Parsing manuscripts…",
  comparing: "Running AI Comparison…",
  generating: "Generating Insights…",
  done: "Redirecting to Analysis…",
  error: "Analysis Failed — Retry",
};

const ACCEPTED_EXTENSIONS = ["docx", "pdf", "epub", "indd", "txt", "md"];

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8001";

function extOf(filename: string) {
  return filename.split(".").pop()?.toLowerCase() ?? "";
}

function iconFor(ext: string) {
  return ext === "pdf" ? FileType : FileText;
}

export default function UploadPage() {
  const router = useRouter();
  const [files, setFiles] = useState<ManuscriptFile[]>([]);
  const [correctionsFile, setCorrectionsFile] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  const [stage, setStage] = useState<AnalysisStage>("idle");
  const [errorMsg, setErrorMsg] = useState("");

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
      rawFile: f,
    }));
    setFiles((prev) => [...prev, ...newEntries]);
    newEntries.forEach((entry) => simulateUpload(entry.id));
  }, []);

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files?.length) addFiles(e.dataTransfer.files);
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

  const handleCorrectionsChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.[0]) {
      setCorrectionsFile(e.target.files[0]);
      e.target.value = "";
    }
  };

  const handleAnalyze = async () => {
    if (files.length < 1) return;
    setErrorMsg("");
    clearAIAnalysisResult();

    const completed = files.filter((f) => f.status === "completed");
    if (completed.length < 1) return;

    // Use first two files as v1 and v2 (or duplicate v1 as v2 if only one)
    const v1 = completed[0].rawFile;
    const v2 = completed.length >= 2 ? completed[1].rawFile : completed[0].rawFile;

    try {
      // Stage: uploading
      setStage("uploading");
      await new Promise((r) => setTimeout(r, 600));

      // Stage: parsing
      setStage("parsing");
      await new Promise((r) => setTimeout(r, 500));

      // Stage: AI comparing (real API call)
      setStage("comparing");

      const formData = new FormData();
      formData.append("file_v1", v1, v1.name);
      formData.append("file_v2", v2, v2.name);
      if (correctionsFile) {
        formData.append("corrections_file", correctionsFile, correctionsFile.name);
      }

      let result;
      try {
        const res = await fetch(`${BACKEND_URL}/api/ai/analyze`, {
          method: "POST",
          body: formData,
        });

        if (!res.ok) {
          const err = await res.json().catch(() => ({ detail: res.statusText }));
          throw new Error(err.detail || "Analysis request failed");
        }

        result = await res.json();
      } catch (fetchErr) {
        // Backend unavailable — use demo/fallback result
        console.warn("Backend unavailable, using demo result:", fetchErr);
        result = {
          trust_score: 87.4,
          structural_integrity: 91.2,
          semantic_consistency: 85.7,
          citation_accuracy: 88.9,
          summary:
            "Demo mode: The backend is not running. A mock analysis is shown below. Start the backend with start-backend.bat and re-upload to get real Gemini-powered results.",
          diff_hunks: [
            {
              chapter: "Chapter 1 — Introduction",
              original: v1.name + " (original content)",
              revised: v2.name + " (revised content)",
              type: "modification",
              significance: "medium",
              reason: "Content was updated between versions.",
            },
            {
              chapter: "Chapter 3 — Methodology",
              original: "The study employed a qualitative approach.",
              revised: "The study employed a mixed-methods approach.",
              type: "modification",
              significance: "high",
              reason: "Methodology description was significantly changed.",
            },
          ],
          corrections_matched: correctionsFile
            ? [
                {
                  correction_text: "Refer to corrections file",
                  matched_hunk: "Chapter 3 — Methodology",
                  confidence: 0.85,
                  status: "applied",
                },
              ]
            : [],
          recommendations: [
            {
              priority: "High",
              category: "Semantic",
              text: "Start the backend server and configure GEMINI_API_KEY for real AI analysis.",
            },
            {
              priority: "Medium",
              category: "Structural",
              text: "Review the methodology section change for consistency with abstract.",
            },
          ],
          powered_by: "heuristic",
        };
      }

      // Stage: generating
      setStage("generating");
      await new Promise((r) => setTimeout(r, 700));

      // Save to sessionStorage
      saveAIAnalysisResult(result);

      // Stage: done
      setStage("done");
      setTimeout(() => {
        router.push("/ai-analysis");
      }, 800);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setErrorMsg(message);
      setStage("error");
    }
  };

  const isAnalyzing =
    stage !== "idle" && stage !== "done" && stage !== "error";
  const canAnalyze =
    files.length > 0 &&
    files.some((f) => f.status === "completed") &&
    !isAnalyzing &&
    stage !== "done";

  return (
    <AppShell>
      <div className="max-w-5xl mx-auto space-y-8 animate-fade-in">


        {/* Header */}
        <div className="animate-slide-up">
          <h2 className="text-3xl font-bold text-foreground">
            Upload Manuscript Versions
          </h2>
          <p className="text-muted-foreground mt-2">
            Securely upload and sequence your document iterations for AI trust
            analysis.
          </p>
        </div>

        {/* Error banner */}
        {stage === "error" && errorMsg && (
          <div className="flex items-start gap-3 bg-destructive/10 border border-destructive/30 text-destructive rounded-lg p-4 animate-fade-in">
            <AlertCircle className="h-5 w-5 mt-0.5 shrink-0" />
            <div>
              <p className="font-semibold text-sm">Analysis failed</p>
              <p className="text-sm mt-0.5 opacity-90">{errorMsg}</p>
            </div>
          </div>
        )}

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
            "rounded-2xl border-2 border-dashed p-12 flex flex-col items-center justify-center text-center cursor-pointer relative overflow-hidden transition-all duration-300 animate-slide-up stagger-1",
            "bg-card/90 backdrop-blur-xl hover:shadow-[0_0_25px_rgba(6,182,212,0.2)]",
            isDragOver
              ? "border-accent bg-accent/5 scale-[1.01]"
              : "border-border hover:border-accent/50"
          )}
        >
          <div className="w-20 h-20 rounded-full bg-muted/50 flex items-center justify-center mb-6">
            <UploadCloud className="h-9 w-9 text-accent" />
          </div>
          <h3 className="text-lg font-semibold text-foreground mb-2">
            Drag &amp; drop files here or click to browse
          </h3>
          <p className="text-sm text-muted-foreground mb-6">
            Upload at least 2 versions for AI comparison (DOCX, PDF, TXT)
          </p>
          <div className="flex flex-wrap gap-3 mt-2 justify-center">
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
            accept=".docx,.pdf,.epub,.indd,.txt,.md"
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
              Drag to reorder. First = original, second = revised for AI
              comparison.
            </p>

            {files.length === 0 ? (
              <p className="text-sm text-muted-foreground italic py-6">
                No files uploaded yet. Drop at least 2 manuscript versions above.
              </p>
            ) : (
              <div className="space-y-3">
                {files.map((file, index) => {
                  const Icon = iconFor(file.ext);
                  const isCompleted = file.status === "completed";
                  const vLabel =
                    index === 0
                      ? "V1 — Original"
                      : index === 1
                      ? "V2 — Revised"
                      : `V${index + 1}`;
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
                            <span className="text-xs font-semibold px-2 py-0.5 rounded bg-muted text-muted-foreground whitespace-nowrap">
                              {vLabel}
                            </span>
                            <span className="text-foreground truncate">
                              {file.name}
                            </span>
                          </div>

                          {isCompleted ? (
                            <div className="flex items-center gap-1.5 text-accent px-3 py-1 rounded bg-accent/10 border border-accent/20 shrink-0">
                              <CheckCircle2 className="h-3.5 w-3.5" />
                              <span className="text-xs font-semibold">
                                Ready
                              </span>
                            </div>
                          ) : (
                            <span className="text-xs font-mono text-primary shrink-0">
                              Uploading… {Math.round(file.progress)}%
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
                Attach errata or correction logs for AI to match against changes.
              </p>
              <div
                onClick={() => correctionsInputRef.current?.click()}
                className="border border-dashed border-border rounded-lg p-4 h-32 flex flex-col items-center justify-center text-center cursor-pointer hover:border-accent/50 transition-colors relative"
              >
                <FilePlus2 className="h-5 w-5 text-muted-foreground mb-2" />
                <span className="text-xs font-semibold text-muted-foreground truncate max-w-full px-2">
                  {correctionsFile ? correctionsFile.name : "Browse Errata"}
                </span>
                {correctionsFile && (
                  <span className="text-xs text-accent mt-1">✓ Attached</span>
                )}
                <input
                  ref={correctionsInputRef}
                  type="file"
                  className="hidden"
                  onChange={handleCorrectionsChange}
                />
              </div>
            </div>

            {/* AI Info card */}
            <div className="bg-primary/5 border border-primary/20 rounded-lg p-4 space-y-2">
              <div className="flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-primary" />
                <span className="text-sm font-semibold text-primary">
                  Powered by Gemini AI
                </span>
              </div>
              <p className="text-xs text-muted-foreground leading-relaxed">
                Gemini 1.5 Flash semantically compares your manuscripts,
                detects structural and semantic changes, matches errata, and
                generates editorial recommendations.
              </p>
            </div>

            {/* Final action */}
            <div className="flex flex-col gap-3">
              {/* Progress indicator */}
              {isAnalyzing && (
                <div className="space-y-2">
                  {(
                    [
                      "uploading",
                      "parsing",
                      "comparing",
                      "generating",
                    ] as AnalysisStage[]
                  ).map((s) => (
                    <div key={s} className="flex items-center gap-2">
                      <div
                        className={cn(
                          "w-2 h-2 rounded-full",
                          stage === s
                            ? "bg-primary animate-pulse"
                            : ["done"].includes(stage) ||
                              ["uploading", "parsing", "comparing", "generating"].indexOf(
                                stage
                              ) >
                                [
                                  "uploading",
                                  "parsing",
                                  "comparing",
                                  "generating",
                                ].indexOf(s)
                            ? "bg-accent"
                            : "bg-muted-foreground/30"
                        )}
                      />
                      <span
                        className={cn(
                          "text-xs",
                          stage === s
                            ? "text-primary font-semibold"
                            : "text-muted-foreground"
                        )}
                      >
                        {STAGE_LABELS[s]}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              <Button
                disabled={!canAnalyze}
                onClick={handleAnalyze}
                className="w-full h-12 px-8 rounded-[10px] bg-primary hover:bg-primary/90 text-primary-foreground font-semibold gap-2 disabled:opacity-40 transition-all"
              >
                <Sparkles
                  className={cn(
                    "h-4 w-4",
                    isAnalyzing && "animate-spin"
                  )}
                />
                {stage === "idle" || stage === "error"
                  ? STAGE_LABELS["idle"]
                  : STAGE_LABELS[stage]}
              </Button>

              {canAnalyze && stage === "idle" && (
                <p className="text-xs text-center text-muted-foreground">
                  {files.filter((f) => f.status === "completed").length} version
                  {files.filter((f) => f.status === "completed").length > 1
                    ? "s"
                    : ""}{" "}
                  ready — Gemini will compare V1 vs V2
                </p>
              )}
              {!canAnalyze && files.length > 0 && stage === "idle" && (
                <p className="text-xs text-center text-muted-foreground animate-pulse">
                  Waiting for uploads to complete…
                </p>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}