"use client";

import { ArrowLeft, CheckCircle2, Clock3, ExternalLink, XCircle } from "lucide-react";
import Link from "next/link";

import { PageHeader } from "@/components/dashboard/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAutoApplyQueue } from "@/hooks/use-auto-apply";
import { formatDate } from "@/utils/format";

export default function AutoApplyQueuePage() {
  const { data, isLoading, isError } = useAutoApplyQueue();
  if (isLoading) return <Skeleton className="h-80 w-full" />;
  return <div><PageHeader title="Auto Apply Queue" description="Eligible jobs are prepared for the guarded executor. CAPTCHA, MFA, and missing fields always require review." actions={<Button asChild variant="outline"><Link href="/dashboard/auto-apply"><ArrowLeft className="h-4 w-4" /> Settings</Link></Button>} />
    {isError ? <p className="py-12 text-center text-sm text-muted-foreground">Couldn’t load the queue.</p> : !data?.length ? <p className="py-12 text-center text-sm text-muted-foreground">No jobs have been evaluated yet. Run an eligibility scan from Auto Apply settings.</p> : <div className="space-y-3">{data.map((item) => <Card key={item.id}><CardContent className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between"><div><div className="flex items-center gap-2"><Link href={`/dashboard/jobs/${item.job_id}`} className="font-semibold hover:text-primary hover:underline">{item.job_title}</Link><Badge variant={item.status === "pending" || item.status === "completed" ? "success" : "secondary"}>{item.status.replace("_", " ")}</Badge></div><p className="mt-1 text-sm text-muted-foreground">{item.company} · queued {formatDate(item.queued_at)}</p>{item.skip_reason && <p className="mt-2 flex items-center gap-1 text-sm text-destructive"><XCircle className="h-4 w-4" />{item.skip_reason}</p>}</div><div className="flex items-center gap-3 text-sm"><span>AI <strong>{item.match_score?.toFixed(0) ?? "—"}</strong></span><span>ATS <strong>{item.ats_score?.toFixed(0) ?? "—"}</strong></span>{item.source_url && <Button asChild variant="outline" size="sm"><a href={item.source_url} target="_blank" rel="noreferrer"><ExternalLink className="h-4 w-4" /> Job</a></Button>}</div></CardContent></Card>)}</div>}
  </div>;
}
