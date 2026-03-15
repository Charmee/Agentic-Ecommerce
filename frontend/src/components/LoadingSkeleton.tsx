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
    <div className={`space-y-4 ${containerClassName}`}>
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className={`bg-gradient-to-r from-gray-100 via-purple-50/60 to-gray-100
                     bg-[length:200%_100%] animate-shimmer rounded-2xl border border-purple-50 ${rowClassName}`}
        />
      ))}
    </div>
  );
}
