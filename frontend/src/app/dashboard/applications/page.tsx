"use client";

import { Plus, Search, Trash2, Briefcase, FileText, CheckCircle2, Upload } from "lucide-react";
import { useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { StatusBadge } from "@/components/dashboard/status-badge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "@/components/ui/toast";
import { APPLICATION_STATUS_CONFIG } from "@/constants";
import {
  useApplications,
  useCreateApplication,
  useDeleteApplication,
  useUpdateApplication,
} from "@/hooks/use-applications";
import { useJobSearch } from "@/hooks/use-jobs";
import type { Application, ApplicationStatus } from "@/types/application";
import { formatRelativeTime } from "@/utils/format";

export default function ApplicationsPage() {
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [isAddOpen, setIsAddOpen] = useState(false);

  // New application form state
  const [selectedJobId, setSelectedJobId] = useState("");
  const [newStatus, setNewStatus] = useState<ApplicationStatus>("saved");
  const [newNotes, setNewNotes] = useState("");

  const { data: applications, isLoading, isError } = useApplications();
  const { data: jobs } = useJobSearch({ limit: 50 });
  const createApplication = useCreateApplication();
  const updateApplication = useUpdateApplication();
  const deleteApplication = useDeleteApplication();

  const filteredApplications = applications?.filter((app) => {
    const matchesStatus = statusFilter === "all" || app.status === statusFilter;
    const matchesSearch =
      search === "" || app.id.toLowerCase().includes(search.toLowerCase()) || app.notes?.toLowerCase().includes(search.toLowerCase());
    return matchesStatus && matchesSearch;
  });

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedJobId) {
      toast.error("Please select a job to track.");
      return;
    }

    createApplication.mutate(
      { job_id: selectedJobId, status: newStatus, notes: newNotes },
      {
        onSuccess: () => {
          toast.success("Application added to tracker");
          setIsAddOpen(false);
          setSelectedJobId("");
          setNewNotes("");
        },
        onError: () => toast.error("Failed to add application"),
      },
    );
  };

  const handleStatusChange = (appId: string, status: ApplicationStatus) => {
    updateApplication.mutate(
      { id: appId, payload: { status } },
      {
        onSuccess: () => toast.success("Status updated"),
        onError: () => toast.error("Failed to update status"),
      },
    );
  };

  const handleDelete = (appId: string) => {
    deleteApplication.mutate(appId, {
      onSuccess: () => toast.success("Application deleted"),
      onError: () => toast.error("Failed to delete application"),
    });
  };

  return (
    <div>
      <PageHeader
        title="Applications Tracker"
        description="Manage, update status, track notes, and monitor your job applications."
        actions={
          <Dialog open={isAddOpen} onOpenChange={setIsAddOpen}>
            <DialogTrigger asChild>
              <Button variant="gradient">
                <Plus className="h-4 w-4 mr-1" /> Add Application
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-md">
              <DialogHeader>
                <DialogTitle>Track New Application</DialogTitle>
              </DialogHeader>
              <form onSubmit={handleCreate} className="space-y-4 pt-2">
                <div className="space-y-2">
                  <Label>Target Job</Label>
                  <Select value={selectedJobId} onValueChange={setSelectedJobId}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select a job role..." />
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
                  <Label>Initial Status</Label>
                  <Select value={newStatus} onValueChange={(val) => setNewStatus(val as ApplicationStatus)}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {Object.entries(APPLICATION_STATUS_CONFIG).map(([key, cfg]) => (
                        <SelectItem key={key} value={key}>
                          {cfg.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Notes / Referral Info (Optional)</Label>
                  <Textarea
                    placeholder="E.g., Referred by John, phone interview scheduled..."
                    value={newNotes}
                    onChange={(e) => setNewNotes(e.target.value)}
                  />
                </div>

                <div className="flex justify-end gap-2 pt-2">
                  <Button type="button" variant="outline" onClick={() => setIsAddOpen(false)}>
                    Cancel
                  </Button>
                  <Button type="submit" variant="gradient" isLoading={createApplication.isPending}>
                    Save Application
                  </Button>
                </div>
              </form>
            </DialogContent>
          </Dialog>
        }
      />

      {/* Filter and Search controls */}
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <Tabs value={statusFilter} onValueChange={setStatusFilter} className="w-full sm:w-auto">
          <TabsList className="flex flex-wrap h-auto gap-1">
            <TabsTrigger value="all">All</TabsTrigger>
            <TabsTrigger value="saved">Saved</TabsTrigger>
            <TabsTrigger value="applied">Applied</TabsTrigger>
            <TabsTrigger value="in_review">In Review</TabsTrigger>
            <TabsTrigger value="interview">Interview</TabsTrigger>
            <TabsTrigger value="offer">Offer</TabsTrigger>
            <TabsTrigger value="rejected">Rejected</TabsTrigger>
          </TabsList>
        </Tabs>

        <div className="relative w-full sm:w-64">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search notes or IDs..."
            className="pl-9"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      {/* Applications Content */}
      {isLoading ? (
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-24 w-full" />
          ))}
        </div>
      ) : isError ? (
        <Card className="p-8 text-center text-muted-foreground">
          Unable to load applications. Please verify backend service connectivity.
        </Card>
      ) : filteredApplications && filteredApplications.length > 0 ? (
        <div className="grid gap-4 sm:grid-cols-1 lg:grid-cols-2">
          {filteredApplications.map((app) => {
            const jobDetails = jobs?.find((j) => j.id === app.job_id);

            return (
              <Card key={app.id} className="relative overflow-hidden transition-all hover:border-primary/40">
                <CardHeader className="flex flex-row items-start justify-between pb-2">
                  <div>
                    <CardTitle className="text-base font-semibold">
                      {jobDetails?.title || `Application #${app.id.slice(0, 8)}`}
                    </CardTitle>
                    <p className="text-sm text-muted-foreground">
                      {jobDetails?.company || "Target Company"}
                    </p>
                  </div>
                  <StatusBadge status={app.status} />
                </CardHeader>
                <CardContent className="space-y-3 pt-2">
                  <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                    <span>Updated {formatRelativeTime(app.updated_at)}</span>
                    {app.match_score && (
                      <Badge variant="secondary" className="text-accent-cyan">
                        Match: {Math.round(app.match_score)}%
                      </Badge>
                    )}
                    {app.ats_score && (
                      <Badge variant="secondary" className="text-accent-emerald">
                        ATS: {Math.round(app.ats_score)}%
                      </Badge>
                    )}
                  </div>

                  {app.notes && (
                    <p className="text-xs bg-muted/60 p-2 rounded text-muted-foreground italic">
                      &quot;{app.notes}&quot;
                    </p>
                  )}

                  <div className="flex items-center justify-between pt-2 border-t border-border/60">
                    <div className="flex items-center gap-2">
                      <Label className="text-xs text-muted-foreground">Status:</Label>
                      <Select
                        value={app.status}
                        onValueChange={(val) => handleStatusChange(app.id, val as ApplicationStatus)}
                      >
                        <SelectTrigger className="h-7 text-xs w-[130px]">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {Object.entries(APPLICATION_STATUS_CONFIG).map(([stKey, stCfg]) => (
                            <SelectItem key={stKey} value={stKey} className="text-xs">
                              {stCfg.label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>

                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-8 text-destructive hover:bg-destructive/10 hover:text-destructive"
                      onClick={() => handleDelete(app.id)}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      ) : (
        <Card className="p-12 text-center">
          <Briefcase className="h-10 w-10 mx-auto text-muted-foreground/60 mb-3" />
          <h3 className="font-semibold text-lg">No Applications Found</h3>
          <p className="text-sm text-muted-foreground mt-1 mb-4">
            {statusFilter !== "all"
              ? `No applications currently matching status "${statusFilter}".`
              : "Start by saving jobs from the Job Search page or adding a custom application."}
          </p>
          <Button variant="gradient" onClick={() => setIsAddOpen(true)}>
            <Plus className="h-4 w-4 mr-1" /> Add Application
          </Button>
        </Card>
      )}
    </div>
  );
}
