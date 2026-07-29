"use client";

import { ArrowLeft, BriefcaseBusiness, CalendarDays, ExternalLink, MapPin, Sparkles, Target } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";

import { PageHeader } from "@/components/dashboard/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useJob } from "@/hooks/use-jobs";
import { formatCurrency, formatDate } from "@/utils/format";

function salaryLabel(minimum: number | null, maximum: number | null, currency: string): string {
  if (minimum == null && maximum == null) return "Not specified";
  if (minimum == null) return `Up to ${formatCurrency(maximum, currency)}`;
  if (maximum == null) return `From ${formatCurrency(minimum, currency)}`;
  return `${formatCurrency(minimum, currency)} – ${formatCurrency(maximum, currency)}`;
}

function DetailSkeleton() {
  return (
    <div className="space-y-6">
      <Skeleton className="h-8 w-48" />
      <Skeleton className="h-48 w-full" />
      <Skeleton className="h-72 w-full" />
    </div>
  );
}

export default function JobDetailsPage() {
  const params = useParams<{ jobId: string }>();
  const { data: job, isLoading, isError } = useJob(params.jobId);

  if (isLoading) return <DetailSkeleton />;

  if (isError || !job) {
    return (
      <div className="py-12 text-center">
        <h1 className="font-display text-2xl font-bold">Job not available</h1>
        <p className="mt-2 text-sm text-muted-foreground">This job may have been removed or is no longer accessible.</p>
        <Button asChild variant="outline" className="mt-6">
          <Link href="/dashboard/jobs"><ArrowLeft className="h-4 w-4" /> Back to jobs</Link>
        </Button>
      </div>
    );
  }

  const sourceUrl = job.source_url?.trim() ?? "";
  const hasSourceUrl = Boolean(sourceUrl);

  function applyNow() {
    if (sourceUrl) window.open(sourceUrl, "_blank", "noopener,noreferrer");
  }

  return (
    <div>
      <PageHeader
        title={job.title}
        description={job.company}
        actions={
          <Button asChild variant="outline">
            <Link href="/dashboard/jobs"><ArrowLeft className="h-4 w-4" /> Back to jobs</Link>
          </Button>
        }
      />

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_20rem]">
        <div className="space-y-6">
          <Card>
            <CardContent className="flex flex-wrap gap-x-6 gap-y-3 p-6 text-sm text-muted-foreground">
              {job.location && <span className="flex items-center gap-2"><MapPin className="h-4 w-4" />{job.location}</span>}
              <span className="flex items-center gap-2"><BriefcaseBusiness className="h-4 w-4" />{job.employment_type ?? "Employment type not specified"}</span>
              <span className="flex items-center gap-2"><CalendarDays className="h-4 w-4" />Posted {formatDate(job.posted_at)}</span>
              {job.is_remote && <Badge variant="secondary">Remote</Badge>}
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Description</CardTitle></CardHeader>
            <CardContent><p className="whitespace-pre-wrap text-sm leading-7 text-muted-foreground">{job.description || "No description provided."}</p></CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Skills</CardTitle></CardHeader>
            <CardContent>
              {job.skills?.length ? (
                <div className="flex flex-wrap gap-2">
                  {job.skills.map((skill) => <Badge key={skill} variant="secondary">{skill}</Badge>)}
                </div>
              ) : <p className="text-sm text-muted-foreground">No skills listed for this role.</p>}
            </CardContent>
          </Card>
        </div>

        <aside className="space-y-6">
          <Card>
            <CardHeader><CardTitle>Role details</CardTitle></CardHeader>
            <CardContent className="space-y-4 text-sm">
              <div><p className="text-muted-foreground">Company</p><p className="mt-1 font-medium">{job.company}</p></div>
              <div><p className="text-muted-foreground">Salary</p><p className="mt-1 font-medium">{salaryLabel(job.salary_min, job.salary_max, job.currency)}</p></div>
              <div><p className="text-muted-foreground">Posted date</p><p className="mt-1 font-medium">{formatDate(job.posted_at)}</p></div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Match insights</CardTitle></CardHeader>
            <CardContent className="space-y-4 text-sm text-muted-foreground">
              <div className="flex items-center gap-2"><Target className="h-4 w-4 text-primary" />ATS Match <span className="ml-auto text-xs">Coming soon</span></div>
              <div className="flex items-center gap-2"><Sparkles className="h-4 w-4 text-accent-cyan" />AI Match <span className="ml-auto text-xs">Coming soon</span></div>
            </CardContent>
          </Card>

          <Button className="w-full" size="lg" onClick={applyNow} disabled={!hasSourceUrl} title={!hasSourceUrl ? "No application link is available for this job" : undefined}>
            <ExternalLink className="h-4 w-4" /> Apply Now
          </Button>
        </aside>
      </div>
    </div>
  );
}
