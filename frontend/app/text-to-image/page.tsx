"use client";

import React, { useState, useEffect } from "react";
import {
  Navbar,
  FileUpload,
  StatusBadge,
  TaskCard,
  Alert,
  LoadingSpinner,
  ToastContainer,
} from "@/components";
import { generateTextToImage, getTaskResult, cancelTask } from "@/lib/api";
import { useStore } from "@/lib/store";
import { DEFAULT_PARAMS, POLL_INTERVAL } from "@/lib/constants";
import { useToast } from "@/components/Alert";

export default function TextToImagePage() {
  const [prompt, setPrompt] = useState("");
  const [negativePrompt, setNegativePrompt] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [height, setHeight] = useState(DEFAULT_PARAMS.IMAGE_GENERATION.height);
  const [width, setWidth] = useState(DEFAULT_PARAMS.IMAGE_GENERATION.width);
  const [steps, setSteps] = useState(
    DEFAULT_PARAMS.IMAGE_GENERATION.num_inference_steps,
  );
  const [guidance, setGuidance] = useState(
    DEFAULT_PARAMS.IMAGE_GENERATION.guidance_scale,
  );
  const [seed, setSeed] = useState<number | "">("");

  const { tasks, addTask, updateTask, removeTask, clearTasks } = useStore();
  const toast = useToast();

  // Filter tasks for this page
  const textToImageTasks = tasks.filter((t) => t.type === "text_to_image");

  // Poll for task results
  useEffect(() => {
    const interval = setInterval(async () => {
      for (const task of textToImageTasks) {
        if (task.status === "pending" || task.status === "processing") {
          try {
            const result = await getTaskResult(task.id, "text-to-image");
            if (result.status !== task.status) {
              updateTask(task.id, {
                status: result.status,
                result: result.result,
                completedAt: result.completed_at,
              });
              if (result.status === "completed") {
                toast.success("Image generated successfully!");
              } else if (result.status === "failed") {
                toast.error(`Generation failed: ${result.error_message}`);
              }
            }
          } catch (error) {
            console.error("Error polling task:", error);
          }
        }
      }
    }, POLL_INTERVAL);

    return () => clearInterval(interval);
  }, [textToImageTasks, updateTask, toast]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!prompt.trim()) {
      toast.error("Please enter a prompt");
      return;
    }

    setIsLoading(true);
    try {
      const taskResponse = await generateTextToImage({
        prompt,
        negative_prompt: negativePrompt,
        num_inference_steps: steps,
        guidance_scale: guidance,
        height,
        width,
        seed: seed === "" ? undefined : (seed as number),
      });

      addTask({
        id: taskResponse.task_id,
        type: "text_to_image",
        status: taskResponse.status,
        prompt,
        createdAt: taskResponse.created_at,
      });

      setPrompt("");
      setNegativePrompt("");
      toast.success("Generation started!");
    } catch (error: any) {
      toast.error(error.message || "Failed to generate image");
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancel = async (taskId: string) => {
    try {
      await cancelTask(taskId, "text-to-image");
      updateTask(taskId, { status: "cancelled" });
      toast.success("Task cancelled");
    } catch (error: any) {
      toast.error(error.message || "Failed to cancel task");
    }
  };

  return (
    <>
      <Navbar onClearHistory={() => clearTasks()} />
      <ToastContainer />
      <main className="min-h-screen bg-gradient-to-br from-primary/5 via-transparent to-secondary/5 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
            🖼️ Text to Image
          </h1>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Form */}
            <div className="lg:col-span-2">
              <form onSubmit={handleGenerate} className="card space-y-6">
                <div>
                  <label className="label">Prompt</label>
                  <textarea
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Describe the image you want to generate..."
                    className="textarea h-24"
                    disabled={isLoading}
                  />
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                    Be descriptive for better results
                  </p>
                </div>

                <div>
                  <label className="label">Negative Prompt (Optional)</label>
                  <textarea
                    value={negativePrompt}
                    onChange={(e) => setNegativePrompt(e.target.value)}
                    placeholder="What to avoid in the image..."
                    className="textarea h-16"
                    disabled={isLoading}
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label">Height</label>
                    <select
                      value={height}
                      onChange={(e) => setHeight(Number(e.target.value))}
                      className="input"
                      disabled={isLoading}
                    >
                      <option value={256}>256</option>
                      <option value={384}>384</option>
                      <option value={512}>512</option>
                      <option value={640}>640</option>
                      <option value={768}>768</option>
                    </select>
                  </div>
                  <div>
                    <label className="label">Width</label>
                    <select
                      value={width}
                      onChange={(e) => setWidth(Number(e.target.value))}
                      className="input"
                      disabled={isLoading}
                    >
                      <option value={256}>256</option>
                      <option value={384}>384</option>
                      <option value={512}>512</option>
                      <option value={640}>640</option>
                      <option value={768}>768</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label">Inference Steps: {steps}</label>
                    <input
                      type="range"
                      min="10"
                      max="150"
                      value={steps}
                      onChange={(e) => setSteps(Number(e.target.value))}
                      className="w-full"
                      disabled={isLoading}
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      Higher = better quality, slower
                    </p>
                  </div>
                  <div>
                    <label className="label">
                      Guidance Scale: {guidance.toFixed(1)}
                    </label>
                    <input
                      type="range"
                      min="1"
                      max="20"
                      step="0.5"
                      value={guidance}
                      onChange={(e) => setGuidance(Number(e.target.value))}
                      className="w-full"
                      disabled={isLoading}
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      Higher = follow prompt closely
                    </p>
                  </div>
                </div>

                <div>
                  <label className="label">Seed (Optional)</label>
                  <input
                    type="number"
                    value={seed}
                    onChange={(e) =>
                      setSeed(
                        e.target.value === "" ? "" : Number(e.target.value),
                      )
                    }
                    placeholder="Leave empty for random"
                    className="input"
                    disabled={isLoading}
                  />
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="btn-primary w-full flex items-center justify-center gap-2"
                >
                  {isLoading ? (
                    <>
                      <LoadingSpinner size="sm" />
                      Generating...
                    </>
                  ) : (
                    "Generate Image"
                  )}
                </button>
              </form>
            </div>

            {/* Recent Tasks */}
            <div className="space-y-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Recent Generations
              </h2>
              {textToImageTasks.length === 0 ? (
                <div className="card text-center py-8 text-gray-500">
                  <p>No generations yet</p>
                </div>
              ) : (
                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  {textToImageTasks.map((task) => (
                    <TaskCard key={task.id} task={task} onRemove={removeTask}>
                      {task.result?.file_path &&
                        task.status === "completed" && (
                          <img
                            src={`${process.env.NEXT_PUBLIC_API_URL}/${task.result.file_path}`}
                            alt="Generated"
                            className="w-full h-32 object-cover rounded-lg"
                          />
                        )}
                      {(task.status === "pending" ||
                        task.status === "processing") && (
                        <button
                          onClick={() => handleCancel(task.id)}
                          className="btn-danger w-full text-sm"
                        >
                          Cancel
                        </button>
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
