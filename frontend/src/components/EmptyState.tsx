import { ReactNode } from "react";

interface EmptyStateProps {
  icon: ReactNode;
  message: string;
  subMessage?: string;
  cta?: ReactNode;
}

export default function EmptyState({ icon, message, subMessage, cta }: EmptyStateProps) {
  return (
    <div className="text-center py-16 bg-white rounded-2xl border border-purple-50">
      <div className="flex justify-center mb-3">{icon}</div>
      <p className="text-gray-400 font-medium">{message}</p>
      {subMessage && <p className="text-gray-300 text-sm mt-1">{subMessage}</p>}
      {cta && <div className="mt-4">{cta}</div>}
    </div>
  );
}
