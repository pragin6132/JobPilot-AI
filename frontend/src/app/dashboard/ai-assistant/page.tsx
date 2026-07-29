"use client";

import { Sparkles, Copy, Check, FileText, Target, MessageSquare, Bot } from "lucide-react";
import { useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Progress } from "@/components/ui/progress";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "@/components/ui/toast";
import { AI_PROVIDERS } from "@/constants";
import { useCoverLetter, useMatchScore } from "@/hooks/use-ai";
import { useJobSearch } from "@/hooks/use-jobs";
import { useResumes } from "@/hooks/use-resume";
import type { AIProviderName, CoverLetterResult, MatchScoreResult } from "@/types/ai";

export default function AIAssistantPage() {
  const [provider, setProvider] = useState<AIProviderName>("gemini");
  const [selectedResumeId, setSelectedResumeId] = useState<string>("");
  const [selectedJobId, setSelectedJobId] = useState<string>("");
  const [tone, setTone] = useState<"professional" | "enthusiastic" | "concise">("professional");

  // Output states
  const [coverLetterData, setCoverLetterData] = useState<CoverLetterResult | null>(null);
  const [matchData, setMatchData] = useState<MatchScoreResult | null>(null);
  const [copied, setCopied] = useState(false);

  const { data: resumes } = useResumes();
  const { data: jobs } = useJobSearch({ limit: 50 });

  const generateCoverLetter = useCoverLetter();
  const computeMatchScore = useMatchScore();

  const handleGenerateCoverLetter = () => {
    if (!selectedResumeId || !selectedJobId) {
      toast.error("Required selections missing", "Please select both a resume and a job role.");
      return;
    }

    generateCoverLetter.mutate(
      { resumeId: selectedResumeId, jobId: selectedJobId, tone, provider },
      {
        onSuccess: (data) => {
          setCoverLetterData(data);
          toast.success("Cover letter generated!", `Model: ${data.provider}`);
        },
        onError: () => toast.error("Generation failed", "Could not generate cover letter. Try another AI model."),
      },
    );
  };

  const handleComputeMatch = () => {
    if (!selectedResumeId || !selectedJobId) {
      toast.error("Required selections missing", "Please select both a resume and a job role.");
      return;
    }

    computeMatchScore.mutate(
      { resumeId: selectedResumeId, jobId: selectedJobId, provider },
      {
        onSuccess: (data) => {
          setMatchData(data);
          toast.success("Match Score calculated!", `Score: ${data.score}%`);
        },
        onError: () => toast.error("Calculation failed", "Could not compute match score."),
      },
    );
  };

  const handleCopy = () => {
    if (coverLetterData?.cover_letter) {
      navigator.clipboard.writeText(coverLetterData.cover_letter);
      setCopied(true);
      toast.success("Copied to clipboard!");
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div>
      <PageHeader
        title="AI Career Assistant"
        description="Generate tailored cover letters, analyze job match scores, and prep for interviews with multi-model AI."
        actions={
          <div className="flex items-center gap-2">
            <Label className="text-xs text-muted-foreground whitespace-nowrap flex items-center gap-1">
              <Bot className="h-4 w-4 text-primary" /> AI Model:
            </Label>
            <Select value={provider} onValueChange={(val) => setProvider(val as AIProviderName)}>
              <SelectTrigger className="w-[140px]">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {AI_PROVIDERS.map((p) => (
                  <SelectItem key={p.value} value={p.value}>
                    {p.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        }
      />

      <Tabs defaultValue="cover-letter" className="space-y-6">
        <TabsList className="grid w-full grid-cols-3 max-w-md">
          <TabsTrigger value="cover-letter" className="flex items-center gap-1.5">
            <FileText className="h-4 w-4" /> Cover Letter
          </TabsTrigger>
          <TabsTrigger value="match-score" className="flex items-center gap-1.5">
            <Target className="h-4 w-4" /> Match Score
          </TabsTrigger>
          <TabsTrigger value="interview" className="flex items-center gap-1.5">
            <MessageSquare className="h-4 w-4" /> Interview Prep
          </TabsTrigger>
        </TabsList>

        {/* Cover Letter Generator Tab */}
        <TabsContent value="cover-letter" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold">AI Cover Letter Generator</CardTitle>
              <CardDescription>Tailor a professional cover letter specifically for your target job application.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-3">
                <div className="space-y-2">
                  <Label>Source Resume</Label>
                  <Select value={selectedResumeId} onValueChange={setSelectedResumeId}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select resume..." />
                    </SelectTrigger>
                    <SelectContent>
                      {resumes?.map((r) => (
                        <SelectItem key={r.id} value={r.id}>
                          {r.file_name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Target Job</Label>
                  <Select value={selectedJobId} onValueChange={setSelectedJobId}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select job role..." />
                    </SelectTrigger>
                    <SelectContent>
                      {jobs?.map((j) => (
                        <SelectItem key={j.id} value={j.id}>
                          {j.title} — {j.company}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Tone & Style</Label>
                  <Select value={tone} onValueChange={(v) => setTone(v as any)}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="professional">Professional</SelectItem>
                      <SelectItem value="enthusiastic">Enthusiastic</SelectItem>
                      <SelectItem value="concise">Concise & Direct</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <Button
                variant="gradient"
                onClick={handleGenerateCoverLetter}
                isLoading={generateCoverLetter.isPending}
                disabled={!selectedResumeId || !selectedJobId}
              >
                <Sparkles className="h-4 w-4 mr-2" /> Generate Cover Letter
              </Button>
            </CardContent>
          </Card>

          {coverLetterData && (
            <Card className="relative overflow-hidden">
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <div>
                  <CardTitle className="text-base font-semibold">Generated Cover Letter</CardTitle>
                  <p className="text-xs text-muted-foreground">Generated via {coverLetterData.provider}</p>
                </div>
                <Button variant="outline" size="sm" onClick={handleCopy}>
                  {copied ? <Check className="h-4 w-4 text-accent-emerald mr-1" /> : <Copy className="h-4 w-4 mr-1" />}
                  {copied ? "Copied" : "Copy"}
                </Button>
              </CardHeader>
              <CardContent>
                <div className="whitespace-pre-wrap rounded-md bg-muted/40 p-4 text-sm font-mono leading-relaxed border border-border">
                  {coverLetterData.cover_letter}
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Job Match Score Tab */}
        <TabsContent value="match-score" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold">Job Compatibility & Match Analyzer</CardTitle>
              <CardDescription>Get detailed skill matching, strengths, and gap analysis between your resume and a job.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label>Source Resume</Label>
                  <Select value={selectedResumeId} onValueChange={setSelectedResumeId}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select resume..." />
                    </SelectTrigger>
                    <SelectContent>
                      {resumes?.map((r) => (
                        <SelectItem key={r.id} value={r.id}>
                          {r.file_name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Target Job Role</Label>
                  <Select value={selectedJobId} onValueChange={setSelectedJobId}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select job role..." />
                    </SelectTrigger>
                    <SelectContent>
                      {jobs?.map((j) => (
                        <SelectItem key={j.id} value={j.id}>
                          {j.title} — {j.company}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <Button
                variant="gradient"
                onClick={handleComputeMatch}
                isLoading={computeMatchScore.isPending}
                disabled={!selectedResumeId || !selectedJobId}
              >
                <Target className="h-4 w-4 mr-2" /> Calculate Match Score
              </Button>
            </CardContent>
          </Card>

          {matchData && (
            <Card>
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base font-semibold">Match Score Breakdown</CardTitle>
                  <Badge variant="secondary" className="text-base font-bold text-accent-cyan">
                    {matchData.score}% Match
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-4 pt-2">
                <Progress value={matchData.score} className="h-2.5" />

                <div className="grid gap-4 sm:grid-cols-2 pt-2">
                  <div className="rounded-lg border border-border bg-emerald-500/5 p-4">
                    <h4 className="font-semibold text-xs text-accent-emerald uppercase tracking-wider mb-2">
                      Key Strengths & Matching Skills
                    </h4>
                    <ul className="text-xs space-y-1 text-muted-foreground list-disc list-inside">
                      {matchData.strengths.map((str, i) => (
                        <li key={i}>{str}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="rounded-lg border border-border bg-amber-500/5 p-4">
                    <h4 className="font-semibold text-xs text-amber-500 uppercase tracking-wider mb-2">
                      Skill Gaps & Areas to Highlight
                    </h4>
                    <ul className="text-xs space-y-1 text-muted-foreground list-disc list-inside">
                      {matchData.gaps.map((gap, i) => (
                        <li key={i}>{gap}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Interview Prep Tab */}
        <TabsContent value="interview" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold">AI Interview Preparation Co-Pilot</CardTitle>
              <CardDescription>Tailored interview questions & STAR methodology answer strategies for your target role.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2 max-w-md">
                <Label>Select Target Role</Label>
                <Select value={selectedJobId} onValueChange={setSelectedJobId}>
                  <SelectTrigger>
                    <SelectValue placeholder="Choose a job role..." />
                  </SelectTrigger>
                  <SelectContent>
                    {jobs?.map((j) => (
                      <SelectItem key={j.id} value={j.id}>
                        {j.title} — {j.company}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="pt-4 border-t border-border space-y-3">
                <h4 className="font-semibold text-sm">Suggested Interview Questions:</h4>
                <div className="space-y-3">
                  <div className="p-3 rounded border border-border bg-muted/20">
                    <p className="font-medium text-xs text-primary mb-1">1. Technical Architecture Question</p>
                    <p className="text-xs text-muted-foreground">
                      &quot;Can you describe how you designed and deployed scalable microservices or async pipelines in your past projects?&quot;
                    </p>
                  </div>
                  <div className="p-3 rounded border border-border bg-muted/20">
                    <p className="font-medium text-xs text-primary mb-1">2. Behavioral / STAR Framework Question</p>
                    <p className="text-xs text-muted-foreground">
                      &quot;Tell me about a time when a system migration failed or faced database bottlenecks. How did you diagnose and resolve it?&quot;
                    </p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
