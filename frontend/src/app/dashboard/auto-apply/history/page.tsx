"use client";

import { ArrowLeft, History } from "lucide-react";
import Link from "next/link";

import { PageHeader } from "@/components/dashboard/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAutoApplyHistory } from "@/hooks/use-auto-apply";
import { formatDate } from "@/utils/format";

export default function AutoApplyHistoryPage() {
  const { data, isLoading, isError } = useAutoApplyHistory();
  if (isLoading) return <Skeleton className="h-80 w-full" />;
  return <div><PageHeader title="Auto Apply History" description="An audit trail of eligibility decisions and future executor events." actions={<Button asChild variant="outline"><Link href="/dashboard/auto-apply"><ArrowLeft className="h-4 w-4" /> Settings</Link></Button>} />
    {isError ? <p className="py-12 text-center text-sm text-muted-foreground">Couldn’t load history.</p> : !data?.length ? <div className="py-12 text-center text-sm text-muted-foreground"><History className="mx-auto mb-3 h-7 w-7" />No Auto Apply events yet.</div> : <div className="space-y-3">{data.map((item) => <Card key={item.id}><CardContent className="flex flex-col gap-2 p-5 sm:flex-row sm:items-center sm:justify-between"><div><div className="flex items-center gap-2"><Link href={`/dashboard/jobs/${item.job_id}`} className="font-semibold hover:text-primary hover:underline">{item.job_title}</Link><Badge variant={item.status === "pending" || item.status === "completed" ? "success" : "secondary"}>{item.status.replace("_", " ")}</Badge></div><p className="mt-1 text-sm text-muted-foreground">{item.company} · {item.event} · {formatDate(item.created_at)}</p>{item.reason && <p className="mt-2 text-sm text-muted-foreground">{item.reason}</p>}</div><p className="text-sm text-muted-foreground">AI {item.match_score?.toFixed(0) ?? "—"} · ATS {item.ats_score?.toFixed(0) ?? "—"}</p></CardContent></Card>)}</div>}
  </div>;
}
