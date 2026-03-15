"use client";

interface LoadingSkeletonProps {
  rows?: number;
  rowClassName?: string;
  containerClassName?: string;
}

export default function LoadingSkeleton({
  rows = 3,
  rowClassName = "h-24",
  containerClassName = "",
}: LoadingSkeletonProps) {
  return (
    <div className={`animate-pulse space-y-4 ${containerClassName}`}>
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className={`bg-white rounded-2xl border border-purple-50 ${rowClassName}`}
        />
      ))}
    </div>
  );
}
