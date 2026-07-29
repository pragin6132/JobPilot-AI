"use client";

import { FileText, Upload, Sparkles, CheckCircle2, AlertCircle, Eye, RefreshCw } from "lucide-react";
import { useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Progress } from "@/components/ui/progress";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "@/components/ui/toast";
import { useATSScore, useParseResume, useResumes, useUploadResume } from "@/hooks/use-resume";
import { useJobSearch } from "@/hooks/use-jobs";
import type { Resume, ATSScoreResult } from "@/types/ai";
import { formatRelativeTime } from "@/utils/format";

export default function ResumePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [activeResumeForView, setActiveResumeForView] = useState<Resume | null>(null);

  // ATS scanner state
  const [selectedResumeId, setSelectedResumeId] = useState<string>("");
  const [selectedJobId, setSelectedJobId] = useState<string>("");
  const [atsResult, setAtsResult] = useState<ATSScoreResult | null>(null);

  const { data: resumes, isLoading, isError } = useResumes();
  const { data: jobs } = useJobSearch({ limit: 50 });

  const uploadResume = useUploadResume();
  const parseResume = useParseResume();
  const atsScore = useATSScore();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      const ext = file.name.split(".").pop()?.toLowerCase();
      if (!["pdf", "docx"].includes(ext || "")) {
        toast.error("Invalid file format", "Please upload a .pdf or .docx document.");
        return;
      }
      setSelectedFile(file);
    }
  };

  const handleUpload = () => {
    if (!selectedFile) return;
    uploadResume.mutate(selectedFile, {
      onSuccess: () => {
        toast.success("Resume uploaded successfully!", selectedFile.name);
        setSelectedFile(null);
      },
      onError: () => toast.error("Upload failed", "Please try again."),
    });
  };

  const handleParse = (resume: Resume) => {
    parseResume.mutate(resume.id, {
      onSuccess: (data) => {
        toast.success("Resume parsed successfully");
        setActiveResumeForView({ ...resume, parsed_data: data.parsed_data || data });
      },
      onError: () => toast.error("Parsing failed", "Unable to extract text from resume."),
    });
  };

  const handleRunATS = () => {
    if (!selectedResumeId) {
      toast.error("Please select a resume to analyze.");
      return;
    }
    atsScore.mutate(
      { resumeId: selectedResumeId, jobId: selectedJobId || undefined },
      {
        onSuccess: (data) => {
          setAtsResult(data);
          toast.success("ATS Scanner complete!", `Score: ${data.score}%`);
        },
        onError: () => toast.error("ATS Scan failed", "Check your inputs and try again."),
      },
    );
  };

  return (
    <div>
      <PageHeader
        title="Resume Hub & ATS Scanner"
        description="Upload resumes, parse skills with AI, and scan ATS optimization scores."
      />

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Upload Card */}
        <Card className="lg:col-span-1 border-dashed">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Upload className="h-4 w-4 text-primary" /> Upload Resume
            </CardTitle>
            <CardDescription>Supports PDF and DOCX formats up to 10MB.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-col items-center justify-center rounded-lg border-2 border-dashed border-border p-6 text-center hover:bg-muted/30 transition-colors">
              <FileText className="h-10 w-10 text-muted-foreground/60 mb-2" />
              <input
                type="file"
                id="resume-upload"
                className="hidden"
                accept=".pdf,.docx"
                onChange={handleFileChange}
              />
              <label htmlFor="resume-upload" className="cursor-pointer text-sm font-medium text-primary hover:underline">
                {selectedFile ? selectedFile.name : "Click to select a file"}
              </label>
              <p className="text-xs text-muted-foreground mt-1">PDF, DOCX format</p>
            </div>

            {selectedFile && (
              <Button
                variant="gradient"
                className="w-full"
                onClick={handleUpload}
                isLoading={uploadResume.isPending}
              >
                Upload {selectedFile.name}
              </Button>
            )}
          </CardContent>
        </Card>

        {/* ATS Score Checker Card */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Sparkles className="h-4 w-4 text-accent-cyan" /> ATS Optimization Scanner
            </CardTitle>
            <CardDescription>Evaluate how well your resume matches ATS criteria and target job roles.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label>Select Resume</Label>
                <Select value={selectedResumeId} onValueChange={setSelectedResumeId}>
                  <SelectTrigger>
                    <SelectValue placeholder="Choose resume..." />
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
                <Label>Target Job (Optional)</Label>
                <Select value={selectedJobId} onValueChange={setSelectedJobId}>
                  <SelectTrigger>
                    <SelectValue placeholder="General ATS Scan..." />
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
              onClick={handleRunATS}
              isLoading={atsScore.isPending}
              disabled={!selectedResumeId}
            >
              <Sparkles className="h-4 w-4 mr-2" /> Run ATS Analysis
            </Button>

            {atsResult && (
              <div className="mt-4 p-4 rounded-lg border border-border bg-muted/30 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm">ATS Match Rating</span>
                  <Badge variant={atsResult.score >= 75 ? "secondary" : "warning"} className="text-sm font-bold">
                    {atsResult.score}%
                  </Badge>
                </div>
                <Progress value={atsResult.score} className="h-2" />

                {atsResult.issues && atsResult.issues.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-destructive flex items-center gap-1">
                      <AlertCircle className="h-3.5 w-3.5" /> Issues Found:
                    </p>
                    <ul className="text-xs text-muted-foreground list-disc list-inside pl-1 space-y-0.5 mt-1">
                      {atsResult.issues.map((iss, i) => (
                        <li key={i}>{iss}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {atsResult.suggestions && atsResult.suggestions.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-accent-emerald flex items-center gap-1">
                      <CheckCircle2 className="h-3.5 w-3.5" /> Recommendations:
                    </p>
                    <ul className="text-xs text-muted-foreground list-disc list-inside pl-1 space-y-0.5 mt-1">
                      {atsResult.suggestions.map((sug, i) => (
                        <li key={i}>{sug}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Resumes List */}
      <div className="mt-8 space-y-4">
        <h3 className="font-semibold text-lg">Your Uploaded Resumes</h3>
        {isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2">
            {Array.from({ length: 2 }).map((_, i) => (
              <Skeleton key={i} className="h-32 w-full" />
            ))}
          </div>
        ) : isError ? (
          <Card className="p-6 text-center text-muted-foreground">
            Error loading uploaded resumes. Please check backend connection.
          </Card>
        ) : resumes && resumes.length > 0 ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {resumes.map((resume) => (
              <Card key={resume.id} className="relative transition-all hover:border-primary/40">
                <CardHeader className="pb-2">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2">
                      <FileText className="h-5 w-5 text-primary" />
                      <CardTitle className="text-sm font-semibold truncate max-w-[180px]">
                        {resume.file_name}
                      </CardTitle>
                    </div>
                    {resume.is_primary && <Badge variant="secondary">Primary</Badge>}
                  </div>
                  <CardDescription className="text-xs">
                    Uploaded {formatRelativeTime(resume.created_at)}
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-2 flex flex-wrap items-center gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    className="text-xs flex items-center gap-1"
                    onClick={() => handleParse(resume)}
                    isLoading={parseResume.isPending}
                  >
                    <RefreshCw className="h-3 w-3" /> Parse AI
                  </Button>

                  <Dialog>
                    <DialogTrigger asChild>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="text-xs flex items-center gap-1"
                        onClick={() => setActiveResumeForView(resume)}
                      >
                        <Eye className="h-3 w-3" /> View Data
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="sm:max-w-lg">
                      <DialogHeader>
                        <DialogTitle>{resume.file_name} - Parsed Data</DialogTitle>
                      </DialogHeader>
                      <div className="space-y-3 pt-2 text-sm">
                        {activeResumeForView?.parsed_data ? (
                          <>
                            {activeResumeForView.parsed_data.summary && (
                              <div>
                                <Label className="text-xs text-muted-foreground">Summary</Label>
                                <p className="text-xs bg-muted p-2 rounded mt-1">
                                  {activeResumeForView.parsed_data.summary}
                                </p>
                              </div>
                            )}

                            {activeResumeForView.parsed_data.skills && (
                              <div>
                                <Label className="text-xs text-muted-foreground">Skills</Label>
                                <div className="flex flex-wrap gap-1 mt-1">
                                  {activeResumeForView.parsed_data.skills.map((skill, i) => (
                                    <Badge key={i} variant="secondary" className="text-xs">
                                      {skill}
                                    </Badge>
                                  ))}
                                </div>
                              </div>
                            )}
                          </>
                        ) : (
                          <p className="text-xs text-muted-foreground">
                            No parsed metadata extracted yet. Click &quot;Parse AI&quot; to scan details.
                          </p>
                        )}
                      </div>
                    </DialogContent>
                  </Dialog>
                </CardContent>
              </Card>
            ))}
          </div>
        ) : (
          <Card className="p-8 text-center text-muted-foreground">
            No resumes uploaded yet. Use the upload box above to add your first resume.
          </Card>
        )}
      </div>
    </div>
  );
}
