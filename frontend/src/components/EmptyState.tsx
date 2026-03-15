import { ReactNode } from "react";

interface EmptyStateProps {
  icon: ReactNode;
  message: string;
  subMessage?: string;
  cta?: ReactNode;
}

export default function EmptyState({ icon, message, subMessage, cta }: EmptyStateProps) {
  return (
    <div className="text-center py-16 bg-gradient-to-b from-white to-brand-50/30 rounded-2xl border border-purple-50 shadow-card">
      <div className="relative inline-flex mb-5">
        <div className="w-24 h-24 rounded-full bg-brand-50/70 flex items-center justify-center
                       ring-1 ring-brand-100/50 animate-float">
          {icon}
        </div>
        <div className="absolute inset-0 rounded-full bg-brand-100/30 animate-ping [animation-duration:3s]" />
      </div>
      <p className="text-gray-400 font-medium">{message}</p>
      {subMessage && <p className="text-gray-300 text-sm mt-1">{subMessage}</p>}
      {cta && <div className="mt-4">{cta}</div>}
    </div>
  );
}
