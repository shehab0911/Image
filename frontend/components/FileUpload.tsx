import React, { useState, useRef, useEffect } from "react";
import { FiUpload } from "react-icons/fi";
import clsx from "clsx";

interface FileUploadProps {
  onFileSelected: (file: File) => void;
  accept?: string;
  multiple?: boolean;
  className?: string;
  label?: string;
  preview?: boolean;
}

export const FileUpload: React.FC<FileUploadProps> = ({
  onFileSelected,
  accept = "image/*",
  multiple = false,
  className,
  label = "Click or drag to upload",
  preview = true,
}) => {
  const [isDragging, setIsDragging] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      onFileSelected(file);
      if (preview && file.type.startsWith("image/")) {
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreviewUrl(reader.result as string);
        };
        reader.readAsDataURL(file);
      }
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.currentTarget.files;
    if (files && files.length > 0) {
      const file = files[0];
      onFileSelected(file);
      if (preview && file.type.startsWith("image/")) {
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreviewUrl(reader.result as string);
        };
        reader.readAsDataURL(file);
      }
    }
  };

  return (
    <div className={className}>
      <input
        ref={fileInputRef}
        type="file"
        accept={accept}
        multiple={multiple}
        onChange={handleFileInput}
        className="hidden"
      />

      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={clsx(
          "border-2 border-dashed rounded-lg p-8 cursor-pointer transition-all duration-200 text-center",
          isDragging
            ? "border-primary bg-primary/10"
            : "border-gray-300 dark:border-gray-600 hover:border-primary/50",
          previewUrl && "border-solid border-primary",
        )}
      >
        {previewUrl ? (
          <div className="space-y-4">
            <img
              src={previewUrl}
              alt="Preview"
              className="w-full h-32 object-cover rounded-lg mx-auto"
            />
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Click to change file
            </p>
          </div>
        ) : (
          <div className="space-y-2">
            <FiUpload className="mx-auto text-3xl text-gray-400" />
            <p className="font-medium text-gray-700 dark:text-gray-300">
              {label}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              or click to browse
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
