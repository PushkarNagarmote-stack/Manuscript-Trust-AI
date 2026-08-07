import React from "react";
import { Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

interface AIBadgeProps {
  powered_by?: string;
  className?: string;
}

/**
 * A small badge indicating whether AI or heuristic analysis powered the results.
 */
export function AIBadge({ powered_by = "gemini", className }: AIBadgeProps) {
  const isGemini = powered_by === "gemini";

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border",
        isGemini
          ? "bg-primary/10 text-primary border-primary/30"
          : "bg-muted text-muted-foreground border-border",
        className
      )}
    >
      <Sparkles className="h-3 w-3" />
      {isGemini ? "Powered by Gemini AI" : "Heuristic Analysis"}
    </span>
  );
}
