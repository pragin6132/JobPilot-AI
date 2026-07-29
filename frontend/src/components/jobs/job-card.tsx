import { motion } from "framer-motion";
import { Bookmark, MapPin } from "lucide-react";
import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { Job } from "@/types/job";
import { formatCurrency, formatRelativeTime } from "@/utils/format";

export function JobCard({ job, onSave, isSaving }: { job: Job; onSave: (job: Job) => void; isSaving: boolean }) {
  const salary =
    job.salary_min || job.salary_max
      ? `${formatCurrency(job.salary_min, job.currency)} – ${formatCurrency(job.salary_max, job.currency)}`
      : null;

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }}>
      <Card>
        <CardContent className="flex flex-col gap-3 p-5">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h3 className="font-semibold leading-tight">
                <Link href={`/dashboard/jobs/${job.id}`} className="hover:text-primary hover:underline">
                  {job.title}
                </Link>
              </h3>
              <p className="text-sm text-muted-foreground">
                <Link href={`/dashboard/jobs/${job.id}`} className="hover:text-foreground hover:underline">
                  {job.company}
                </Link>
              </p>
            </div>
            <Button variant="outline" size="sm" onClick={() => onSave(job)} isLoading={isSaving}>
              <Bookmark className="h-4 w-4" /> Save
            </Button>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
            {job.location && (
              <span className="flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" /> {job.location}
              </span>
            )}
            {job.is_remote && <Badge variant="secondary">Remote</Badge>}
            {salary && <span>{salary}</span>}
            {job.posted_at && <span>Posted {formatRelativeTime(job.posted_at)}</span>}
          </div>

          <p className="line-clamp-2 text-sm text-muted-foreground">{job.description}</p>

          {job.skills && job.skills.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {job.skills.slice(0, 6).map((skill) => (
                <Badge key={skill} variant="secondary">
                  {skill}
                </Badge>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  );
}
