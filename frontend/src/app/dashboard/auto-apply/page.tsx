"use client";

import { Bot, Play, Save, Settings2 } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "@/components/ui/toast";
import {useAutoApplySettings,useEvaluateAutoApply,useExecuteAutoApply,useSetAutoApplyEnabled,useUpdateAutoApplySettings
} from "@/hooks/use-auto-apply";
import { useResumes } from "@/hooks/use-resume";
import type { AutoApplySettingsPayload } from "@/types/auto-apply";

const emptySettings: AutoApplySettingsPayload = { resume_id: null, minimum_match_score: 70, minimum_ats_score: 60, preferred_titles: [], preferred_locations: [], remote_only: false, daily_application_limit: 10 };
const splitValues = (value: string) => value.split(",").map((item) => item.trim()).filter(Boolean);

export default function AutoApplySettingsPage() {
  const { data: settings, isLoading } = useAutoApplySettings();
  const { data: resumes } = useResumes();
  const save = useUpdateAutoApplySettings();
  const toggle = useSetAutoApplyEnabled();
  const evaluate = useEvaluateAutoApply();
  const execute = useExecuteAutoApply();
  const [form, setForm] = useState<AutoApplySettingsPayload>(emptySettings);

  useEffect(() => { if (settings) setForm({ resume_id: settings.resume_id, minimum_match_score: settings.minimum_match_score, minimum_ats_score: settings.minimum_ats_score, preferred_titles: settings.preferred_titles, preferred_locations: settings.preferred_locations, remote_only: settings.remote_only, daily_application_limit: settings.daily_application_limit }); }, [settings]);
  if (isLoading) return <Skeleton className="h-96 w-full" />;

  const update = <K extends keyof AutoApplySettingsPayload>(key: K, value: AutoApplySettingsPayload[K]) => setForm((current) => ({ ...current, [key]: value }));
  const enabled = settings?.enabled ?? false;
  return <div>
    <PageHeader title="Auto Apply" description="Set safeguards, then have JobPilot score matching roles and prepare an application queue." actions={<><Button asChild variant="outline"><Link href="/dashboard/auto-apply/queue">Queue</Link></Button><Button asChild variant="outline"><Link href="/dashboard/auto-apply/history">History</Link></Button></>} />
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_20rem]">
      <Card><CardHeader><CardTitle className="flex items-center gap-2"><Settings2 className="h-5 w-5 text-primary" />Eligibility settings</CardTitle><CardDescription>Jobs are queued only when they meet every selected threshold. The guarded executor blocks CAPTCHA, MFA, and missing information for manual review.</CardDescription></CardHeader><CardContent><form className="space-y-5" onSubmit={(event) => { event.preventDefault(); save.mutate(form, { onSuccess: () => toast.success("Auto Apply settings saved"), onError: () => toast.error("Couldn’t save settings") }); }}>
        <div className="space-y-2"><Label>Resume</Label><Select value={form.resume_id ?? "none"} onValueChange={(value) => update("resume_id", value === "none" ? null : value)}><SelectTrigger><SelectValue placeholder="Choose a resume" /></SelectTrigger><SelectContent><SelectItem value="none">Use primary resume</SelectItem>{resumes?.map((resume) => <SelectItem key={resume.id} value={resume.id}>{resume.file_name}</SelectItem>)}</SelectContent></Select></div>
        <div className="grid gap-4 sm:grid-cols-2"><div className="space-y-2"><Label>Minimum AI match (0–100)</Label><Input type="number" min="0" max="100" value={form.minimum_match_score} onChange={(event) => update("minimum_match_score", Number(event.target.value))} /></div><div className="space-y-2"><Label>Minimum ATS score (0–100)</Label><Input type="number" min="0" max="100" value={form.minimum_ats_score} onChange={(event) => update("minimum_ats_score", Number(event.target.value))} /></div></div>
        <div className="space-y-2"><Label>Preferred job titles</Label><Input placeholder="Software Engineer, Backend Developer" value={form.preferred_titles.join(", ")} onChange={(event) => update("preferred_titles", splitValues(event.target.value))} /></div>
        <div className="space-y-2"><Label>Preferred locations</Label><Input placeholder="Chennai, Bengaluru, Remote" value={form.preferred_locations.join(", ")} onChange={(event) => update("preferred_locations", splitValues(event.target.value))} /></div>
        <div className="grid gap-4 sm:grid-cols-2"><div className="space-y-2"><Label>Daily queue limit</Label><Input type="number" min="1" max="100" value={form.daily_application_limit} onChange={(event) => update("daily_application_limit", Number(event.target.value))} /></div><label className="flex items-end gap-2 pb-2 text-sm"><input type="checkbox" checked={form.remote_only} onChange={(event) => update("remote_only", event.target.checked)} /> Remote roles only</label></div>
        <Button type="submit" isLoading={save.isPending}><Save className="h-4 w-4" /> Save settings</Button>
      </form></CardContent></Card>
      <div className="space-y-6"><Card><CardHeader><CardTitle className="flex items-center gap-2"><Bot className="h-5 w-5 text-accent-cyan" />Engine status</CardTitle></CardHeader><CardContent className="space-y-4"><p className="text-sm text-muted-foreground">{enabled ? "Auto Apply is enabled. Run a scan to score jobs and populate the queue." : "Auto Apply is disabled. Enable it after choosing your safeguards."}</p><Button className="w-full" variant={enabled ? "outline" : "gradient"} onClick={() => toggle.mutate(!enabled)} isLoading={toggle.isPending}>{enabled ? "Disable Auto Apply" : "Enable Auto Apply"}</Button><Button className="w-full" onClick={() => evaluate.mutate(undefined, { onSuccess: (result) => toast.success(`Scanned ${result.evaluated} jobs: ${result.queued} queued, ${result.skipped} skipped.`), onError: () => toast.error("Unable to run scan. Check your resume and settings.") })} disabled={!enabled} isLoading={evaluate.isPending}><Play className="h-4 w-4" /> Run eligibility scan</Button><Button
  className="w-full"
  variant="gradient"
  onClick={() =>
    execute.mutate(undefined, {
      onSuccess: (result) =>
        toast.success(
          `Processed ${result.processed} jobs • ${result.completed} completed • ${result.failed} failed • ${result.manual_review} manual review`
        ),
      onError: () => toast.error("Auto Apply execution failed"),
    })
  }
  disabled={!enabled}
  isLoading={execute.isPending}
>
  <Play className="h-4 w-4" />
  Execute Auto Apply
</Button></CardContent></Card></div>
    </div>
  </div>;
}
