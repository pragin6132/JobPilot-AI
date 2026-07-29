"use client";

import { BarChart3, TrendingUp, CheckCircle, Sparkles, PieChart, Layers } from "lucide-react";

import { PageHeader } from "@/components/dashboard/page-header";
import { StatCard } from "@/components/dashboard/stat-card";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { APPLICATION_STATUS_CONFIG } from "@/constants";
import { useApplicationFunnel } from "@/hooks/use-ai";
import { useApplications } from "@/hooks/use-applications";

export default function AnalyticsPage() {
  const { data: funnelData, isLoading: funnelLoading, isError } = useApplicationFunnel();
  const { data: applications } = useApplications();

  const funnel = funnelData?.funnel;
  const total = funnelData?.total ?? 0;

  const appliedCount = funnel?.applied ?? 0;
  const inReviewCount = funnel?.in_review ?? 0;
  const interviewCount = funnel?.interview ?? 0;
  const offerCount = funnel?.offer ?? 0;

  // Calculate percentages
  const responseRate = total > 0 ? Math.round(((inReviewCount + interviewCount + offerCount) / total) * 100) : 0;
  const interviewRate = total > 0 ? Math.round((interviewCount / total) * 100) : 0;
  const offerRate = total > 0 ? Math.round((offerCount / total) * 100) : 0;

  return (
    <div>
      <PageHeader
        title="Job Search Analytics"
        description="Monitor application conversion rates, response metrics, and funnel progression."
      />

      {/* Top Stat Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4 mb-6">
        {funnelLoading ? (
          Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-24 w-full" />)
        ) : (
          <>
            <StatCard label="Total Tracked" value={total} icon={Layers} accent="primary" delay={0} />
            <StatCard label="Response Rate" value={`${responseRate}%`} icon={TrendingUp} accent="cyan" delay={0.05} />
            <StatCard label="Interview Rate" value={`${interviewRate}%`} icon={BarChart3} accent="primary" delay={0.1} />
            <StatCard label="Offer Rate" value={`${offerRate}%`} icon={CheckCircle} accent="emerald" delay={0.15} />
          </>
        )}
      </div>

      {/* Application Funnel Chart */}
      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center gap-2">
              <PieChart className="h-4 w-4 text-primary" /> Application Funnel Progression
            </CardTitle>
            <CardDescription>Breakdown of applications across each recruitment pipeline stage.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            {funnelLoading ? (
              <div className="space-y-4">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Skeleton key={i} className="h-8 w-full" />
                ))}
              </div>
            ) : isError ? (
              <p className="text-center text-sm text-muted-foreground py-8">
                Unable to load analytics funnel data.
              </p>
            ) : funnel ? (
              Object.entries(APPLICATION_STATUS_CONFIG).map(([statusKey, cfg]) => {
                const count = funnel[statusKey as keyof typeof funnel] || 0;
                const percentage = total > 0 ? Math.round((count / total) * 100) : 0;

                return (
                  <div key={statusKey} className="space-y-1.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium">{cfg.label}</span>
                      <span className="text-muted-foreground font-semibold">
                        {count} ({percentage}%)
                      </span>
                    </div>
                    <Progress value={percentage} className="h-2.5" />
                  </div>
                );
              })
            ) : null}
          </CardContent>
        </Card>

        {/* AI Performance Insights */}
        <Card className="lg:col-span-1">
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-accent-cyan" /> Search Insights
            </CardTitle>
            <CardDescription>Data-driven recommendations to boost your response rate.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="p-3 rounded border border-border bg-muted/30 text-xs space-y-1">
              <span className="font-semibold text-primary">Resume Optimization:</span>
              <p className="text-muted-foreground">
                Applications with customized cover letters receive up to 40% higher response rates.
              </p>
            </div>

            <div className="p-3 rounded border border-border bg-muted/30 text-xs space-y-1">
              <span className="font-semibold text-accent-cyan">Application Velocity:</span>
              <p className="text-muted-foreground">
                You have {total} active job applications tracked. Aiming for 5-10 quality applications per week yields optimal results.
              </p>
            </div>

            <div className="p-3 rounded border border-border bg-muted/30 text-xs space-y-1">
              <span className="font-semibold text-accent-emerald">Follow-up Reminder:</span>
              <p className="text-muted-foreground">
                Remember to follow up on applications that have been in &quot;Applied&quot; status for more than 7 days.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
