import React from "react";
import { FiLoader } from "react-icons/fi";
import clsx from "clsx";

interface LoadingSpinnerProps {
  size?: "sm" | "md" | "lg";
  className?: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = "md",
  className,
}) => {
  const sizeClasses = {
    sm: "w-4 h-4",
    md: "w-8 h-8",
    lg: "w-12 h-12",
  };

  return (
    <FiLoader className={clsx("animate-spin", sizeClasses[size], className)} />
  );
};

interface SkeletonProps {
  count?: number;
  height?: string;
  className?: string;
}

export const Skeleton: React.FC<SkeletonProps> = ({
  count = 1,
  height = "h-4",
  className,
}) => {
  return (
    <div className={clsx("space-y-2", className)}>
      {Array(count)
        .fill(0)
        .map((_, i) => (
          <div
            key={i}
            className={clsx(
              "bg-gray-200 dark:bg-gray-700 rounded animate-pulse",
              height,
            )}
          />
        ))}
    </div>
  );
};

interface ProgressBarProps {
  progress: number;
  label?: string;
  showLabel?: boolean;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  progress,
  label,
  showLabel = true,
}) => {
  const percentage = Math.min(Math.max(progress, 0), 100);

  return (
    <div className="space-y-2">
      <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-3 overflow-hidden">
        <div
          className="bg-gradient-to-r from-primary to-secondary h-full transition-all duration-300 rounded-full"
          style={{ width: `${percentage}%` }}
        />
      </div>
      {showLabel && (
        <p className="text-sm font-medium text-gray-600 dark:text-gray-400">
          {label || `${percentage}%`}
        </p>
      )}
    </div>
  );
};
