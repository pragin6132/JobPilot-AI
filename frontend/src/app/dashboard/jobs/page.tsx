"use client";

import { Search } from "lucide-react";
import { useState } from "react";

import { PageHeader } from "@/components/dashboard/page-header";
import { JobCard } from "@/components/jobs/job-card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "@/components/ui/toast";
import { useCreateApplication } from "@/hooks/use-applications";
import { useDebounce } from "@/hooks/use-debounce";
import { useJobSearch } from "@/hooks/use-jobs";
import type { Job } from "@/types/job";

export default function JobsPage() {
  const [query, setQuery] = useState("");
  const [location, setLocation] = useState("");
  const debouncedQuery = useDebounce(query);
  const debouncedLocation = useDebounce(location);

  const { data: jobs, isLoading, isError } = useJobSearch({ query: debouncedQuery, location: debouncedLocation, limit: 20 });
  const createApplication = useCreateApplication();

  function handleSave(job: Job) {
    createApplication.mutate(
      { job_id: job.id, status: "saved" },
      {
        onSuccess: () => toast.success("Saved to your tracker", job.title),
        onError: () => toast.error("Couldn't save this job", "Please try again."),
      },
    );
  }

  return (
    <div>
      <PageHeader title="Job search" description="Search roles and save the ones worth applying to." />

      <div className="mb-6 flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Job title or company"
            className="pl-9"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
        <Input
          placeholder="Location (optional)"
          className="sm:max-w-xs"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
        />
      </div>

      {isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-40 w-full" />
          ))}
        </div>
      ) : isError ? (
        <p className="py-12 text-center text-sm text-muted-foreground">
          Couldn&apos;t load jobs right now. Check that the backend API is running and try again.
        </p>
      ) : jobs && jobs.length > 0 ? (
        <div className="grid gap-4 sm:grid-cols-2">
          {jobs.map((job) => (
            <JobCard key={job.id} job={job} onSave={handleSave} isSaving={createApplication.isPending} />
          ))}
        </div>
      ) : (
        <p className="py-12 text-center text-sm text-muted-foreground">
          No jobs match your search yet. Try a broader title or clear the location filter.
        </p>
      )}
    </div>
  );
}
