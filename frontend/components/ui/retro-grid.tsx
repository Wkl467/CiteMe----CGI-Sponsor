import { cn } from "@/lib/utils"

interface RetroGridProps extends React.HTMLAttributes<HTMLDivElement> {
  className?: string
  angle?: number
  cellSize?: number
  opacity?: number
  lightLineColor?: string
  darkLineColor?: string
}

export function RetroGrid({
  className,
  ...props
}: RetroGridProps) {

  return (
    <div
      className={cn(
        "pointer-events-none absolute inset-0 bg-white dark:bg-black",
        className
      )}
      {...props}
    >
      {/*
      <div className="absolute inset-0 [transform:rotateX(var(--grid-angle))]">
        <div className="animate-grid ..." />
      </div>

      <div className="absolute inset-0 bg-gradient-to-t from-white to-transparent to-90% dark:from-black" />
      */}
    </div>
  )
}
