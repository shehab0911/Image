import React from "react";
import { FiLoader } from "react-icons/fi";
import clsx from "clsx";

interface StatusBadgeProps {
  status: string;
  processingTime?: number;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({
  status,
  processingTime,
}) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case "pending":
        return "bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200";
      case "processing":
        return "bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200";
      case "completed":
        return "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200";
      case "failed":
        return "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200";
      case "cancelled":
        return "bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200";
      default:
        return "bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200";
    }
  };

  const getStatusLabel = (status: string) => {
    return status.charAt(0).toUpperCase() + status.slice(1);
  };

  return (
    <div
      className={clsx(
        "inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm font-medium",
        getStatusColor(status),
      )}
    >
      {status === "processing" && <FiLoader className="animate-spin" />}
      <span>{getStatusLabel(status)}</span>
      {processingTime && status === "completed" && (
        <span className="text-xs opacity-75">
          ({processingTime.toFixed(1)}s)
        </span>
      )}
    </div>
  );
};

interface TaskCardProps {
  task: {
    id: string;
    type: string;
    status: string;
    prompt?: string;
    createdAt: string;
    completedAt?: string;
    processingTime?: number;
    result?: any;
  };
  onRemove?: (id: string) => void;
  children?: React.ReactNode;
}

export const TaskCard: React.FC<TaskCardProps> = ({
  task,
  onRemove,
  children,
}) => {
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  return (
    <div className="card space-y-4">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white truncate">
            {task.type.replace(/_/g, " ")}
          </h3>
          {task.prompt && (
            <p className="text-sm text-gray-600 dark:text-gray-400 truncate mt-1">
              {task.prompt}
            </p>
          )}
          <p className="text-xs text-gray-500 dark:text-gray-500 mt-2">
            Created: {formatDate(task.createdAt)}
          </p>
        </div>
        <StatusBadge
          status={task.status}
          processingTime={task.processingTime}
        />
      </div>

      {children}

      {onRemove && (
        <button
          onClick={() => onRemove(task.id)}
          className="btn-secondary w-full"
        >
          Remove
        </button>
      )}
    </div>
  );
};
