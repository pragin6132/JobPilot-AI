import { cn } from "@/utils/cn";
import { initials } from "@/utils/format";

interface AvatarProps {
  name: string;
  src?: string | null;
  className?: string;
}

function Avatar({ name, src, className }: AvatarProps) {
  return (
    <div
      className={cn(
        "flex h-9 w-9 shrink-0 items-center justify-center overflow-hidden rounded-full bg-gradient-to-br from-primary-500 to-accent-cyan text-sm font-semibold text-white",
        className,
      )}
    >
      {src ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={src} alt={name} className="h-full w-full object-cover" />
      ) : (
        initials(name)
      )}
    </div>
  );
}

export { Avatar };
