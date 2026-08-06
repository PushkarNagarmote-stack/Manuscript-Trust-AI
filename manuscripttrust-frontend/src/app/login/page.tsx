import Link from "next/link";
import { Mail, Lock, ArrowRight, UserPlus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export default function LoginPage() {
  return (
    <main className="min-h-screen flex items-center justify-center relative overflow-hidden bg-background">
      {/* Gradient background effects */}
      <div className="absolute inset-0 z-0 pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary opacity-20 rounded-full blur-[120px] mix-blend-screen" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-accent opacity-20 rounded-full blur-[120px] mix-blend-screen" />
      </div>

      {/* Login container */}
      <div className="relative z-10 w-full max-w-[440px] px-6">
        <div className="bg-card/90 backdrop-blur-xl border border-border rounded-2xl p-6 shadow-2xl">
          {/* Header */}
          <div className="flex flex-col items-center text-center mb-8">
            <div className="h-16 w-16 mb-4 rounded-lg bg-primary/20 flex items-center justify-center">
              <span className="text-2xl font-bold text-primary">MT</span>
            </div>
            <h1 className="text-4xl font-bold text-foreground mb-2 tracking-tight">
              ManuscriptTrust <span className="text-primary">AI</span>
            </h1>
            <p className="text-base text-muted-foreground">
              AI-Powered Editorial Version Intelligence
            </p>
          </div>

          {/* Form */}
          <form className="space-y-4">
            <div className="space-y-2">
              <Label
                htmlFor="email"
                className="text-xs uppercase tracking-wider text-muted-foreground"
              >
                Email Address
              </Label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground pointer-events-none" />
                <Input
                  id="email"
                  name="email"
                  type="email"
                  required
                  placeholder="analyst@enterprise.soc"
                  className="h-12 pl-10 bg-transparent border-border rounded-[10px] focus-visible:ring-2 focus-visible:ring-primary"
                />
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <Label
                  htmlFor="password"
                  className="text-xs uppercase tracking-wider text-muted-foreground"
                >
                  Password
                </Label>
                <Link
                  href="#"
                  className="text-xs font-semibold text-accent hover:text-foreground transition-colors"
                >
                  Forgot Password?
                </Link>
              </div>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground pointer-events-none" />
                <Input
                  id="password"
                  name="password"
                  type="password"
                  required
                  placeholder="••••••••"
                  className="h-12 pl-10 bg-transparent border-border rounded-[10px] focus-visible:ring-2 focus-visible:ring-primary"
                />
              </div>
            </div>

            <div className="pt-2">
              <Button
                type="submit"
                className="w-full h-12 rounded-[10px] bg-primary hover:bg-primary/90 text-primary-foreground font-semibold"
              >
                Secure Log In
                <ArrowRight className="ml-2 h-5 w-5" />
              </Button>
            </div>

            <div className="pt-8 border-t border-border text-center mt-3">
              <p className="text-xs uppercase tracking-wider text-muted-foreground mb-2">
                New to ManuscriptTrust?
              </p>
              <Link
                href="#"
                className="w-full flex justify-center items-center h-12 border border-accent text-accent hover:bg-accent hover:text-accent-foreground font-semibold rounded-[10px] transition-all"
              >
                Create Enterprise Account
                <UserPlus className="ml-2 h-5 w-5" />
              </Link>
            </div>
          </form>

          {/* Footer */}
          <div className="mt-8 text-center">
            <p className="text-xs text-muted-foreground">
              Enterprise SSO access requires active SOC provisioning.
              <br />
              <Link
                href="#"
                className="text-accent hover:underline mt-1 inline-block"
              >
                Contact Security Admin
              </Link>
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}