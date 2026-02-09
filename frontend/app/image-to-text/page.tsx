"use client";

import React, { useState, useEffect } from "react";
import {
  Navbar,
  FileUpload,
  StatusBadge,
  TaskCard,
  ToastContainer,
} from "@/components";
import {
  captionImage,
  extractTextOCR,
  understandImage,
  getTaskResult,
} from "@/lib/api";
import { useStore } from "@/lib/store";
import { POLL_INTERVAL, IMAGE_TO_TEXT_MODES } from "@/lib/constants";
import { useToast } from "@/components/Alert";
import { LoadingSpinner } from "@/components/Loading";

export default function ImageToTextPage() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [mode, setMode] = useState<"caption" | "ocr" | "understand">("caption");
  const [returnMultiple, setReturnMultiple] = useState(false);

  const { tasks, addTask, updateTask, removeTask, clearTasks } = useStore();
  const toast = useToast();

  const textExtractionTasks = tasks.filter((t) => t.type === "image_to_text");

  useEffect(() => {
    const interval = setInterval(async () => {
      for (const task of textExtractionTasks) {
        if (task.status === "pending" || task.status === "processing") {
          try {
            const result = await getTaskResult(task.id, "image-to-text");
            if (result.status !== task.status) {
              updateTask(task.id, {
                status: result.status,
                result: result.result,
                completedAt: result.completed_at,
              });
              if (result.status === "completed") {
                toast.success("Analysis complete!");
              } else if (result.status === "failed") {
                toast.error(`Analysis failed: ${result.error_message}`);
              }
            }
          } catch (error) {
            console.error("Error polling task:", error);
          }
        }
      }
    }, POLL_INTERVAL);

    return () => clearInterval(interval);
  }, [textExtractionTasks, updateTask, toast]);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!imageFile) {
      toast.error("Please select an image");
      return;
    }

    setIsLoading(true);
    try {
      let taskResponse;

      if (mode === "caption") {
        taskResponse = await captionImage(imageFile, returnMultiple);
      } else if (mode === "ocr") {
        taskResponse = await extractTextOCR(imageFile);
      } else {
        taskResponse = await understandImage(imageFile);
      }

      addTask({
        id: taskResponse.task_id,
        type: "image_to_text",
        status: taskResponse.status,
        prompt: `${mode.toUpperCase()} Analysis`,
        createdAt: taskResponse.created_at,
      });

      setImageFile(null);
      toast.success("Analysis started!");
    } catch (error: any) {
      toast.error(error.message || "Failed to analyze image");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      <Navbar onClearHistory={() => clearTasks()} />
      <ToastContainer />
      <main className="min-h-screen bg-gradient-to-br from-amber-50 dark:from-amber-900/20 via-transparent to-orange-50 dark:to-orange-900/20 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
            📝 Image to Text
          </h1>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <form onSubmit={handleAnalyze} className="card space-y-6">
                <div>
                  <label className="label">Upload Image</label>
                  <FileUpload
                    onFileSelected={setImageFile}
                    accept="image/*"
                    label="Upload an image to analyze"
                  />
                </div>

                <div>
                  <label className="label">Analysis Mode</label>
                  <div className="grid grid-cols-3 gap-3">
                    {[
                      {
                        id: "caption" as const,
                        label: "Caption",
                        desc: "Generate descriptions",
                      },
                      {
                        id: "ocr" as const,
                        label: "OCR",
                        desc: "Extract text",
                      },
                      {
                        id: "understand" as const,
                        label: "Understand",
                        desc: "Analyze content",
                      },
                    ].map((option) => (
                      <button
                        key={option.id}
                        type="button"
                        onClick={() => setMode(option.id)}
                        className={`p-3 rounded-lg border-2 transition-all ${
                          mode === option.id
                            ? "border-primary bg-primary/10"
                            : "border-gray-200 dark:border-gray-700"
                        }`}
                        disabled={isLoading}
                      >
                        <p className="font-semibold text-sm">{option.label}</p>
                        <p className="text-xs text-gray-600 dark:text-gray-400">
                          {option.desc}
                        </p>
                      </button>
                    ))}
                  </div>
                </div>

                {mode === "caption" && (
                  <div className="flex items-center gap-3">
                    <input
                      type="checkbox"
                      id="multiple"
                      checked={returnMultiple}
                      onChange={(e) => setReturnMultiple(e.target.checked)}
                      className="w-4 h-4"
                      disabled={isLoading}
                    />
                    <label
                      htmlFor="multiple"
                      className="text-sm text-gray-700 dark:text-gray-300"
                    >
                      Return multiple captions
                    </label>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={isLoading || !imageFile}
                  className="btn-primary w-full flex items-center justify-center gap-2"
                >
                  {isLoading ? (
                    <>
                      <LoadingSpinner size="sm" />
                      Analyzing...
                    </>
                  ) : (
                    `Analyze with ${mode.toUpperCase()}`
                  )}
                </button>
              </form>
            </div>

            <div className="space-y-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Analysis Results
              </h2>
              {textExtractionTasks.length === 0 ? (
                <div className="card text-center py-8 text-gray-500">
                  No analyses yet
                </div>
              ) : (
                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  {textExtractionTasks.map((task) => (
                    <TaskCard key={task.id} task={task} onRemove={removeTask}>
                      {task.status === "completed" && task.result?.result && (
                        <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-3 text-sm space-y-2">
                          {task.result.result.captions && (
                            <div>
                              <p className="font-semibold text-gray-900 dark:text-white">
                                Captions:
                              </p>
                              {Array.isArray(task.result.result.captions) ? (
                                <ul className="list-disc list-inside text-gray-600 dark:text-gray-300">
                                  {task.result.result.captions.map(
                                    (c: string, i: number) => (
                                      <li key={i}>{c}</li>
                                    ),
                                  )}
                                </ul>
                              ) : (
                                <p className="text-gray-600 dark:text-gray-300">
                                  {task.result.result.captions}
                                </p>
                              )}
                            </div>
                          )}
                          {task.result.result.text && (
                            <div>
                              <p className="font-semibold text-gray-900 dark:text-white">
                                Extracted Text:
                              </p>
                              <p className="text-gray-600 dark:text-gray-300 whitespace-pre-wrap">
                                {task.result.result.text}
                              </p>
                            </div>
                          )}
                          {task.result.result.description && (
                            <div>
                              <p className="font-semibold text-gray-900 dark:text-white">
                                Understanding:
                              </p>
                              <p className="text-gray-600 dark:text-gray-300">
                                {task.result.result.description}
                              </p>
                            </div>
                          )}
                        </div>
                      )}
                    </TaskCard>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </main>
    </>
  );
}
