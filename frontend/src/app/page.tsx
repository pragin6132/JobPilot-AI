import { ArrowRight, FileText, Sparkles, Target } from "lucide-react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const FEATURES = [
  {
    icon: Target,
    title: "AI Match Score",
    description: "See exactly how well your resume fits a role before you spend an hour writing a cover letter for it.",
  },
  {
    icon: FileText,
    title: "ATS Score & Resume Parsing",
    description: "Catch the formatting and keyword issues that silently filter you out of automated screening.",
  },
  {
    icon: Sparkles,
    title: "Tailored Cover Letters",
    description: "Generate a cover letter grounded in your real experience — pick Gemini, GPT, Claude, DeepSeek, or Groq.",
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen bg-background">
      <nav className="container flex items-center justify-between py-6">
        <span className="font-display text-xl font-bold text-gradient-ai">JobPilot AI</span>
        <div className="flex items-center gap-3">
          <Button variant="ghost" asChild>
            <Link href="/login">Log in</Link>
          </Button>
          <Button variant="gradient" asChild>
            <Link href="/register">Get started</Link>
          </Button>
        </div>
      </nav>

      <section className="container flex flex-col items-center gap-6 py-24 text-center">
        <span className="rounded-full border border-primary-200 bg-primary-50 px-3 py-1 text-xs font-medium text-primary-700">
          The job search, run by a co-pilot that reads every job description with you
        </span>
        <h1 className="max-w-3xl font-display text-4xl font-bold tracking-tight sm:text-6xl">
          Stop guessing if you&apos;re <span className="text-gradient-ai">a fit</span>.
        </h1>
        <p className="max-w-xl text-lg text-muted-foreground">
          JobPilot AI scores your match, tunes your resume for ATS systems, and drafts your cover letter — so you
          spend your time interviewing, not formatting.
        </p>
        <div className="flex gap-3">
          <Button size="lg" variant="gradient" asChild>
            <Link href="/register">
              Start free <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
          <Button size="lg" variant="outline" asChild>
            <Link href="/login">I already have an account</Link>
          </Button>
        </div>
      </section>

      <section className="container grid gap-6 pb-24 sm:grid-cols-3">
        {FEATURES.map((feature) => (
          <Card key={feature.title} className="animate-slide-up">
            <CardHeader>
              <feature.icon className="h-8 w-8 text-primary" />
              <CardTitle className="mt-2">{feature.title}</CardTitle>
              <CardDescription>{feature.description}</CardDescription>
            </CardHeader>
            <CardContent />
          </Card>
        ))}
      </section>
    </main>
  );
}
