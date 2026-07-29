"use client";

import { Briefcase, FileText, Sparkles, TrendingUp } from "lucide-react";
import Link from "next/link";

import { PageHeader } from "@/components/dashboard/page-header";
import { StatCard } from "@/components/dashboard/stat-card";
import { StatusBadge } from "@/components/dashboard/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useApplicationFunnel } from "@/hooks/use-ai";
import { useApplications } from "@/hooks/use-applications";
import { useResumes } from "@/hooks/use-resume";
import { useAuthStore } from "@/store/auth-store";
import { formatRelativeTime } from "@/utils/format";

export default function DashboardOverviewPage() {
  const user = useAuthStore((state) => state.user);
  const { data: applications, isLoading: applicationsLoading } = useApplications();
  const { data: funnel, isLoading: funnelLoading } = useApplicationFunnel();
  const { data: resumes } = useResumes();

  const activeCount = applications?.filter((a) => !["rejected", "withdrawn"].includes(a.status)).length ?? 0;
  const interviewCount = funnel?.funnel.interview ?? 0;
  const offerCount = funnel?.funnel.offer ?? 0;

  return (
    <div>
      <PageHeader
        title={`Welcome back${user?.full_name ? `, ${user.full_name.split(" ")[0]}` : ""}`}
        description="Here's where your job search stands today."
        actions={
          <Button variant="gradient" asChild>
            <Link href="/dashboard/jobs">Find jobs</Link>
          </Button>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {funnelLoading || applicationsLoading ? (
          Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-[84px]" />)
        ) : (
          <>
            <StatCard label="Active applications" value={activeCount} icon={Briefcase} accent="primary" delay={0} />
            <StatCard label="In interview" value={interviewCount} icon={TrendingUp} accent="cyan" delay={0.05} />
            <StatCard label="Offers" value={offerCount} icon={Sparkles} accent="emerald" delay={0.1} />
            <StatCard label="Resumes on file" value={resumes?.length ?? 0} icon={FileText} accent="primary" delay={0.15} />
          </>
        )}
      </div>

      <Card className="mt-6">
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Recent applications</CardTitle>
          <Button variant="ghost" size="sm" asChild>
            <Link href="/dashboard/applications">View all</Link>
          </Button>
        </CardHeader>
        <CardContent className="space-y-3">
          {applicationsLoading ? (
            Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-14 w-full" />)
          ) : applications && applications.length > 0 ? (
            applications.slice(0, 5).map((application) => (
              <div
                key={application.id}
                className="flex items-center justify-between rounded-md border border-border p-3 text-sm"
              >
                <div>
                  <p className="font-medium">Application #{application.id.slice(0, 8)}</p>
                  <p className="text-xs text-muted-foreground">Updated {formatRelativeTime(application.updated_at)}</p>
                </div>
                <StatusBadge status={application.status} />
              </div>
            ))
          ) : (
            <p className="py-8 text-center text-sm text-muted-foreground">
              No applications yet. Head to{" "}
              <Link href="/dashboard/jobs" className="font-medium text-primary hover:underline">
                Jobs
              </Link>{" "}
              to start tracking one.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
