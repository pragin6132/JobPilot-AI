import { Badge } from "@/components/ui/badge";
import { APPLICATION_STATUS_CONFIG } from "@/constants";
import type { ApplicationStatus } from "@/types/application";
import { cn } from "@/utils/cn";

export function StatusBadge({ status }: { status: ApplicationStatus }) {
  const config = APPLICATION_STATUS_CONFIG[status];
  return <Badge className={cn(config.color, "border-0")}>{config.label}</Badge>;
}
