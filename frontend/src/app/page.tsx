"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getSession } from "@/lib/auth";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    const session = getSession();
    if (session) {
      router.replace("/dashboard");
    } else {
      router.replace("/login");
    }
  }, [router]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-background text-foreground">
      <div className="flex flex-col items-center gap-4">
        <div className="h-12 w-12 rounded-lg bg-primary/20 flex items-center justify-center animate-pulse">
          <span className="text-xl font-bold text-primary">MT</span>
        </div>
        <p className="text-sm text-muted-foreground">Redirecting to ManuscriptTrust AI...</p>
      </div>
    </div>
  );
}
