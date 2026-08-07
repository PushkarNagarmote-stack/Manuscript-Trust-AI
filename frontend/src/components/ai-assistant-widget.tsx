"use client";

import { useEffect, useRef, useState } from "react";
import {
  Sparkles,
  Send,
  X,
  Bot,
  User,
  Trash2,
  ChevronDown,
  Minimize2,
  Maximize2,
  RefreshCw,
  Lightbulb,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { AIBadge } from "@/components/ai-badge";
import { getAIAnalysisResult } from "@/lib/db";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const QUICK_SUGGESTIONS = [
  "Summarize key changes between V1 and V2",
  "Audit citation formatting and accuracy",
  "Draft an errata note for flagged items",
  "Explain how the Trust Score is calculated",
];

const DEFAULT_WELCOME: ChatMessage = {
  id: "welcome-1",
  role: "assistant",
  content:
    "Hello! I am your **ManuscriptTrust AI Assistant** powered by Gemini 1.5 Flash. " +
    "How can I assist you today with manuscript analysis, version diffs, errata tracking, or editorial style recommendations?",
  timestamp: new Date().toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  }),
};

export function AIAssistantWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([DEFAULT_WELCOME]);
  const [inputMsg, setInputMsg] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [poweredBy, setPoweredBy] = useState<"gemini" | "heuristic">("gemini");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    if (isOpen) {
      scrollToBottom();
    }
  }, [messages, isOpen]);

  const handleSend = async (customMsg?: string) => {
    const textToSend = customMsg || inputMsg.trim();
    if (!textToSend || isLoading) return;

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: textToSend,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    };

    setMessages((prev) => [...prev, userMessage]);
    if (!customMsg) setInputMsg("");
    setIsLoading(true);

    // Get current analysis context from sessionStorage if available
    const liveAnalysis = getAIAnalysisResult();
    const contextStr = liveAnalysis
      ? `Trust Score: ${liveAnalysis.trust_score}%. Summary: ${liveAnalysis.summary}. Changes: ${liveAnalysis.diff_hunks.length} diff hunks detected.`
      : undefined;

    try {
      const history = messages
        .filter((m) => m.id !== "welcome-1")
        .map((m) => ({ role: m.role, content: m.content }));

      const res = await fetch(`${BACKEND_URL}/api/ai/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: textToSend,
          history,
          context: contextStr,
        }),
      });

      if (!res.ok) {
        throw new Error(`Chat API error ${res.status}`);
      }

      const data = await res.json();
      setPoweredBy(data.powered_by || "gemini");

      const botMessage: ChatMessage = {
        id: `bot-${Date.now()}`,
        role: "assistant",
        content: data.reply,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch (err) {
      console.warn("AI Chat API offline fallback:", err);
      const fallbackReply =
        `I parsed your request regarding "${textToSend}". ` +
        `(Note: Start backend server at start-backend.bat for live Gemini AI responses.)\n\n` +
        `**Editorial Tip**: Ensure all structural changes between document iterations are cross-checked against your project's style guide and errata logs.`;

      const botMessage: ChatMessage = {
        id: `bot-${Date.now()}`,
        role: "assistant",
        content: fallbackReply,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };
      setMessages((prev) => [...prev, botMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClear = () => {
    setMessages([DEFAULT_WELCOME]);
  };

  return (
    <>
      {/* Floating Toggle Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={cn(
          "fixed bottom-6 right-6 z-50 flex items-center gap-2.5 px-4 py-3 rounded-full font-semibold shadow-2xl transition-all duration-300 active:scale-95 group",
          isOpen
            ? "bg-muted text-foreground border border-border"
            : "bg-primary text-primary-foreground hover:bg-primary/90 shadow-[0_0_25px_rgba(37,99,235,0.4)]"
        )}
      >
        <Sparkles
          className={cn(
            "h-5 w-5 transition-transform duration-300",
            isOpen ? "rotate-90" : "group-hover:scale-110 animate-pulse"
          )}
        />
        <span className="text-sm">
          {isOpen ? "Close Assistant" : "AI Assistant"}
        </span>
        {!isOpen && (
          <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-ping" />
        )}
      </button>

      {/* Floating Chat Drawer */}
      {isOpen && (
        <div
          className={cn(
            "fixed z-50 bg-card/95 backdrop-blur-2xl border border-border rounded-2xl shadow-2xl flex flex-col transition-all duration-300 animate-slide-up overflow-hidden",
            isExpanded
              ? "bottom-6 right-6 w-[calc(100vw-3rem)] max-w-4xl h-[calc(100vh-6rem)]"
              : "bottom-20 right-6 w-96 sm:w-[420px] h-[580px]"
          )}
        >
          {/* Header */}
          <div className="flex items-center justify-between px-5 py-4 border-b border-border bg-muted/40">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-primary/20 border border-primary/30 flex items-center justify-center text-primary">
                <Bot className="h-5 w-5" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="font-bold text-sm text-foreground">
                    ManuscriptTrust AI
                  </h3>
                  <AIBadge powered_by={poweredBy} className="scale-90 px-2 py-0.5" />
                </div>
                <p className="text-[11px] text-muted-foreground">
                  Editorial Assistant • Active
                </p>
              </div>
            </div>

            <div className="flex items-center gap-1 text-muted-foreground">
              <button
                onClick={handleClear}
                title="Clear Chat"
                className="p-1.5 hover:text-foreground hover:bg-muted rounded-md transition-colors"
              >
                <Trash2 className="h-4 w-4" />
              </button>
              <button
                onClick={() => setIsExpanded(!isExpanded)}
                title={isExpanded ? "Collapse" : "Expand"}
                className="p-1.5 hover:text-foreground hover:bg-muted rounded-md transition-colors hidden sm:block"
              >
                {isExpanded ? (
                  <Minimize2 className="h-4 w-4" />
                ) : (
                  <Maximize2 className="h-4 w-4" />
                )}
              </button>
              <button
                onClick={() => setIsOpen(false)}
                title="Close"
                className="p-1.5 hover:text-foreground hover:bg-muted rounded-md transition-colors"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          {/* Quick suggestions bar */}
          <div className="px-4 py-2.5 bg-muted/20 border-b border-border/50 flex gap-2 overflow-x-auto scrollbar-none text-[11px]">
            {QUICK_SUGGESTIONS.map((s, idx) => (
              <button
                key={idx}
                onClick={() => handleSend(s)}
                className="whitespace-nowrap px-2.5 py-1 rounded-full bg-card hover:bg-muted border border-border/60 text-muted-foreground hover:text-foreground transition-all flex items-center gap-1 shrink-0"
              >
                <Lightbulb className="h-3 w-3 text-amber-400" />
                {s}
              </button>
            ))}
          </div>

          {/* Message History */}
          <div className="flex-1 p-4 space-y-4 overflow-y-auto">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={cn(
                  "flex gap-3 max-w-[88%]",
                  msg.role === "user" ? "ml-auto flex-row-reverse" : "mr-auto"
                )}
              >
                <div
                  className={cn(
                    "w-7 h-7 rounded-lg flex items-center justify-center shrink-0 text-xs font-bold border",
                    msg.role === "user"
                      ? "bg-accent/20 text-accent border-accent/30"
                      : "bg-primary/20 text-primary border-primary/30"
                  )}
                >
                  {msg.role === "user" ? (
                    <User className="h-3.5 w-3.5" />
                  ) : (
                    <Bot className="h-3.5 w-3.5" />
                  )}
                </div>

                <div
                  className={cn(
                    "rounded-2xl px-4 py-3 text-xs leading-relaxed space-y-1",
                    msg.role === "user"
                      ? "bg-primary text-primary-foreground rounded-tr-none"
                      : "bg-muted/70 text-foreground border border-border/60 rounded-tl-none"
                  )}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  <span className="block text-[9px] opacity-60 text-right">
                    {msg.timestamp}
                  </span>
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="flex gap-3 mr-auto max-w-[85%]">
                <div className="w-7 h-7 rounded-lg bg-primary/20 text-primary border border-primary/30 flex items-center justify-center shrink-0">
                  <Bot className="h-3.5 w-3.5" />
                </div>
                <div className="bg-muted/70 border border-border/60 rounded-2xl rounded-tl-none px-4 py-3 text-xs flex items-center gap-2 text-muted-foreground">
                  <Sparkles className="h-3.5 w-3.5 animate-spin text-primary" />
                  <span>Gemini is thinking…</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Bar */}
          <div className="p-3 border-t border-border bg-card">
            <div className="flex items-center gap-2 bg-muted/60 border border-border rounded-xl px-3 py-1.5 focus-within:ring-2 focus-within:ring-primary transition-all">
              <input
                type="text"
                value={inputMsg}
                onChange={(e) => setInputMsg(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask Gemini about your manuscript..."
                className="bg-transparent border-none outline-none w-full text-xs text-foreground placeholder:text-muted-foreground p-1"
              />
              <button
                onClick={() => handleSend()}
                disabled={!inputMsg.trim() || isLoading}
                className="p-2 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-40 transition-all shrink-0"
              >
                <Send className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
