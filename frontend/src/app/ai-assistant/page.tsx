"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  Sparkles,
  Send,
  Bot,
  User,
  Trash2,
  Lightbulb,
  FileText,
  ShieldCheck,
  GitCompare,
  ArrowRight,
  BookOpen,
  HelpCircle,
} from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { AIBadge } from "@/components/ai-badge";
import { getAIAnalysisResult } from "@/lib/db";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const STARTER_PROMPTS = [
  {
    title: "Version Comparison Summary",
    prompt: "Summarize the key structural and semantic differences between manuscript versions V1 and V2.",
    icon: GitCompare,
  },
  {
    title: "Citation Audit & Errata Check",
    prompt: "Identify any citation discrepancies or missing reference links between versions.",
    icon: FileText,
  },
  {
    title: "Trust Score Explanation",
    prompt: "How is the 98.4% Trust Score computed, and what metrics influence it?",
    icon: ShieldCheck,
  },
  {
    title: "Draft Editorial Notes",
    prompt: "Draft an errata note for the editorial team regarding technical term consistency.",
    icon: BookOpen,
  },
];

const INITIAL_WELCOME: ChatMessage = {
  id: "welcome-full-1",
  role: "assistant",
  content:
    "Welcome to the **ManuscriptTrust AI Assistant** powered by Gemini 1.5 Flash!\n\n" +
    "I am trained on academic publishing standards, manuscript revision control, errata tracking, and trust verification. " +
    "Select a quick prompt below or ask me any question about your manuscript projects.",
  timestamp: new Date().toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  }),
};

export default function AIAssistantPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([INITIAL_WELCOME]);
  const [inputMsg, setInputMsg] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [poweredBy, setPoweredBy] = useState<"gemini" | "heuristic">("gemini");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (customMsg?: string) => {
    const textToSend = customMsg || inputMsg.trim();
    if (!textToSend || isLoading) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: textToSend,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
      }),
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!customMsg) setInputMsg("");
    setIsLoading(true);

    const liveAnalysis = getAIAnalysisResult();
    const contextStr = liveAnalysis
      ? `Trust Score: ${liveAnalysis.trust_score}%. Summary: ${liveAnalysis.summary}. Changes: ${liveAnalysis.diff_hunks.length} diff hunks detected.`
      : undefined;

    try {
      const history = messages
        .filter((m) => m.id !== "welcome-full-1")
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
        throw new Error(`API returned ${res.status}`);
      }

      const data = await res.json();
      setPoweredBy(data.powered_by || "gemini");

      const botMsg: ChatMessage = {
        id: `bot-${Date.now()}`,
        role: "assistant",
        content: data.reply,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.warn("AI Assistant page fallback:", err);
      const fallbackReply =
        `I parsed your request regarding "${textToSend}". ` +
        `(Backend server notice: Start start-backend.bat with your GEMINI_API_KEY set for live Gemini 1.5 Flash responses.)\n\n` +
        `**Editorial Recommendation**: Ensure all structural changes across document iterations undergo peer review before final publishing.`;

      const botMsg: ChatMessage = {
        id: `bot-${Date.now()}`,
        role: "assistant",
        content: fallbackReply,
        timestamp: new Date().toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        }),
      };
      setMessages((prev) => [...prev, botMsg]);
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

  return (
    <AppShell>
      <div className="max-w-5xl mx-auto space-y-6 animate-fade-in pb-8">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 animate-slide-up">
          <div>
            <div className="flex items-center gap-3 mb-1">
              <AIBadge powered_by={poweredBy} />
              <span className="text-xs text-muted-foreground">
                Model: Gemini 1.5 Flash
              </span>
            </div>
            <h2 className="text-3xl font-bold text-foreground flex items-center gap-3">
              <Bot className="h-8 w-8 text-primary" />
              AI Editorial Assistant
            </h2>
            <p className="text-muted-foreground mt-1 text-sm">
              Interactive AI co-pilot for manuscript review, diff analysis, and editorial compliance
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setMessages([INITIAL_WELCOME])}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-border text-xs text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
            >
              <Trash2 className="h-3.5 w-3.5" /> Clear History
            </button>
            <Link
              href="/ai-analysis"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-xs font-semibold hover:bg-primary/90 transition-colors"
            >
              View Latest AI Analysis <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>

        {/* Starter Prompts Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 animate-slide-up stagger-1">
          {STARTER_PROMPTS.map((item, idx) => {
            const Icon = item.icon;
            return (
              <div
                key={idx}
                onClick={() => handleSend(item.prompt)}
                className="bg-card/90 border border-border/80 hover:border-primary/50 rounded-xl p-4 cursor-pointer transition-all hover:shadow-lg group flex flex-col justify-between"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="w-8 h-8 rounded-lg bg-primary/10 text-primary flex items-center justify-center group-hover:scale-110 transition-transform">
                    <Icon className="h-4 w-4" />
                  </div>
                  <Sparkles className="h-3.5 w-3.5 text-muted-foreground group-hover:text-primary transition-colors" />
                </div>
                <div>
                  <h4 className="text-xs font-bold text-foreground mb-1">
                    {item.title}
                  </h4>
                  <p className="text-[11px] text-muted-foreground line-clamp-2 leading-relaxed">
                    {item.prompt}
                  </p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Main Chat Interface */}
        <div className="bg-card border border-border rounded-2xl h-[560px] flex flex-col overflow-hidden shadow-xl animate-slide-up stagger-2">
          {/* Chat Messages */}
          <div className="flex-1 p-6 space-y-4 overflow-y-auto">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={cn(
                  "flex gap-4 max-w-[85%]",
                  msg.role === "user" ? "ml-auto flex-row-reverse" : "mr-auto"
                )}
              >
                <div
                  className={cn(
                    "w-8 h-8 rounded-xl flex items-center justify-center shrink-0 text-xs font-bold border",
                    msg.role === "user"
                      ? "bg-accent/20 text-accent border-accent/30"
                      : "bg-primary/20 text-primary border-primary/30"
                  )}
                >
                  {msg.role === "user" ? (
                    <User className="h-4 w-4" />
                  ) : (
                    <Bot className="h-4 w-4" />
                  )}
                </div>

                <div
                  className={cn(
                    "rounded-2xl px-5 py-3.5 text-sm leading-relaxed space-y-2",
                    msg.role === "user"
                      ? "bg-primary text-primary-foreground rounded-tr-none"
                      : "bg-muted/60 text-foreground border border-border/70 rounded-tl-none"
                  )}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  <span className="block text-[10px] opacity-60 text-right">
                    {msg.timestamp}
                  </span>
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="flex gap-4 mr-auto max-w-[80%]">
                <div className="w-8 h-8 rounded-xl bg-primary/20 text-primary border border-primary/30 flex items-center justify-center shrink-0">
                  <Bot className="h-4 w-4" />
                </div>
                <div className="bg-muted/60 border border-border/70 rounded-2xl rounded-tl-none px-5 py-3.5 text-sm flex items-center gap-3 text-muted-foreground">
                  <Sparkles className="h-4 w-4 animate-spin text-primary" />
                  <span>Gemini is generating response…</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Chat Input Bar */}
          <div className="p-4 border-t border-border bg-muted/20">
            <div className="flex items-center gap-3 bg-card border border-border rounded-xl px-4 py-2 focus-within:ring-2 focus-within:ring-primary transition-all shadow-inner">
              <input
                type="text"
                value={inputMsg}
                onChange={(e) => setInputMsg(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask Gemini anything about your manuscript, diffs, or trust reports..."
                className="bg-transparent border-none outline-none w-full text-sm text-foreground placeholder:text-muted-foreground p-1"
              />
              <button
                onClick={() => handleSend()}
                disabled={!inputMsg.trim() || isLoading}
                className="p-2.5 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 disabled:opacity-40 transition-all shrink-0 font-semibold flex items-center gap-2 text-xs"
              >
                <span>Send</span>
                <Send className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
