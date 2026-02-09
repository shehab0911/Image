"use client";

import React from "react";
import {
  Navbar,
  FileUpload,
  StatusBadge,
  TaskCard,
  Alert,
  ToastContainer,
} from "@/components";
import { transformImage, getTaskResult, cancelTask } from "@/lib/api";
import { useStore } from "@/lib/store";
import { DEFAULT_PARAMS, POLL_INTERVAL } from "@/lib/constants";
import { useToast } from "@/components/Alert";
import { useState, useEffect } from "react";

export default function ImageToImagePage() {
  const [prompt, setPrompt] = useState("");
  const [negativePrompt, setNegativePrompt] = useState("");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [strength, setStrength] = useState(
    DEFAULT_PARAMS.IMAGE_TO_IMAGE.strength,
  );
  const [steps, setSteps] = useState(
    DEFAULT_PARAMS.IMAGE_TO_IMAGE.num_inference_steps,
  );
  const [guidance, setGuidance] = useState(
    DEFAULT_PARAMS.IMAGE_TO_IMAGE.guidance_scale,
  );

  const { tasks, addTask, updateTask, removeTask, clearTasks } = useStore();
  const toast = useToast();

  const imageToImageTasks = tasks.filter((t) => t.type === "image_to_image");

  useEffect(() => {
    const interval = setInterval(async () => {
      for (const task of imageToImageTasks) {
        if (task.status === "pending" || task.status === "processing") {
          try {
            const result = await getTaskResult(task.id, "image-to-image");
            if (result.status !== task.status) {
              updateTask(task.id, {
                status: result.status,
                result: result.result,
                completedAt: result.completed_at,
              });
              if (result.status === "completed") {
                toast.success("Image transformed successfully!");
              } else if (result.status === "failed") {
                toast.error(`Transformation failed: ${result.error_message}`);
              }
            }
          } catch (error) {
            console.error("Error polling task:", error);
          }
        }
      }
    }, POLL_INTERVAL);

    return () => clearInterval(interval);
  }, [imageToImageTasks, updateTask, toast]);

  const handleTransform = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!imageFile) {
      toast.error("Please select an image");
      return;
    }

    if (!prompt.trim()) {
      toast.error("Please enter a prompt");
      return;
    }

    setIsLoading(true);
    try {
      const taskResponse = await transformImage(imageFile, {
        prompt,
        negative_prompt: negativePrompt,
        strength,
        num_inference_steps: steps,
        guidance_scale: guidance,
      });

      addTask({
        id: taskResponse.task_id,
        type: "image_to_image",
        status: taskResponse.status,
        prompt,
        createdAt: taskResponse.created_at,
      });

      setPrompt("");
      setNegativePrompt("");
      setImageFile(null);
      toast.success("Transformation started!");
    } catch (error: any) {
      toast.error(error.message || "Failed to transform image");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      <Navbar onClearHistory={() => clearTasks()} />
      <ToastContainer />
      <main className="min-h-screen bg-gradient-to-br from-accent/5 via-transparent to-secondary/5 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
            🎨 Image to Image
          </h1>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <form onSubmit={handleTransform} className="card space-y-6">
                <div>
                  <label className="label">Upload Image</label>
                  <FileUpload
                    onFileSelected={setImageFile}
                    accept="image/*"
                    label="Upload an image to transform"
                  />
                </div>

                <div>
                  <label className="label">Transformation Prompt</label>
                  <textarea
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Describe how you want to transform the image..."
                    className="textarea h-24"
                    disabled={isLoading}
                  />
                </div>

                <div>
                  <label className="label">Negative Prompt (Optional)</label>
                  <textarea
                    value={negativePrompt}
                    onChange={(e) => setNegativePrompt(e.target.value)}
                    placeholder="What to avoid..."
                    className="textarea h-16"
                    disabled={isLoading}
                  />
                </div>

                <div>
                  <label className="label">
                    Strength: {strength.toFixed(2)}
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.05"
                    value={strength}
                    onChange={(e) => setStrength(Number(e.target.value))}
                    className="w-full"
                    disabled={isLoading}
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Lower = keep original, Higher = more transformation
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label">Inference Steps: {steps}</label>
                    <input
                      type="range"
                      min="10"
                      max="100"
                      value={steps}
                      onChange={(e) => setSteps(Number(e.target.value))}
                      className="w-full"
                      disabled={isLoading}
                    />
                  </div>
                  <div>
                    <label className="label">
                      Guidance: {guidance.toFixed(1)}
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
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={isLoading || !imageFile}
                  className="btn-primary w-full"
                >
                  {isLoading ? "Transforming..." : "Transform Image"}
                </button>
              </form>
            </div>

            <div className="space-y-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Transformations
              </h2>
              {imageToImageTasks.length === 0 ? (
                <div className="card text-center py-8 text-gray-500">
                  No transformations yet
                </div>
              ) : (
                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  {imageToImageTasks.map((task) => (
                    <TaskCard key={task.id} task={task} onRemove={removeTask}>
                      {task.result?.file_path &&
                        task.status === "completed" && (
                          <img
                            src={`${process.env.NEXT_PUBLIC_API_URL}/${task.result.file_path}`}
                            alt="Transformed"
                            className="w-full h-32 object-cover rounded-lg"
                          />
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
