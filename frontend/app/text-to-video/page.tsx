"use client";

import React, { useState, useEffect } from "react";
import { Navbar, StatusBadge, TaskCard, ToastContainer } from "@/components";
import { generateTextToVideo, getTaskResult } from "@/lib/api";
import { useStore } from "@/lib/store";
import { DEFAULT_PARAMS, VIDEO_POLL_INTERVAL } from "@/lib/constants";
import { useToast } from "@/components/Alert";
import { LoadingSpinner } from "@/components/Loading";

export default function TextToVideoPage() {
  const [prompt, setPrompt] = useState("");
  const [negativePrompt, setNegativePrompt] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [numFrames, setNumFrames] = useState(
    DEFAULT_PARAMS.VIDEO_GENERATION.num_frames,
  );
  const [fps, setFps] = useState(DEFAULT_PARAMS.VIDEO_GENERATION.fps);
  const [duration, setDuration] = useState(
    DEFAULT_PARAMS.VIDEO_GENERATION.duration,
  );

  const { tasks, addTask, updateTask, removeTask, clearTasks } = useStore();
  const toast = useToast();

  const videoTasks = tasks.filter((t) => t.type === "text_to_video");

  useEffect(() => {
    const interval = setInterval(async () => {
      for (const task of videoTasks) {
        if (task.status === "pending" || task.status === "processing") {
          try {
            const result = await getTaskResult(task.id, "text-to-video");
            if (result.status !== task.status) {
              updateTask(task.id, {
                status: result.status,
                result: result.result,
                completedAt: result.completed_at,
              });
              if (result.status === "completed") {
                toast.success("Video generated successfully!");
              } else if (result.status === "failed") {
                toast.error(`Generation failed: ${result.error_message}`);
              }
            }
          } catch (error) {
            console.error("Error polling task:", error);
          }
        }
      }
    }, VIDEO_POLL_INTERVAL);

    return () => clearInterval(interval);
  }, [videoTasks, updateTask, toast]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!prompt.trim()) {
      toast.error("Please enter a prompt");
      return;
    }

    setIsLoading(true);
    try {
      const taskResponse = await generateTextToVideo({
        prompt,
        negative_prompt: negativePrompt,
        num_frames: numFrames,
        fps: fps,
        duration,
        height: 512,
        width: 512,
      });

      addTask({
        id: taskResponse.task_id,
        type: "text_to_video",
        status: taskResponse.status,
        prompt,
        createdAt: taskResponse.created_at,
      });

      setPrompt("");
      setNegativePrompt("");
      toast.success("Video generation started! This may take a few minutes...");
    } catch (error: any) {
      toast.error(error.message || "Failed to generate video");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      <Navbar onClearHistory={() => clearTasks()} />
      <ToastContainer />
      <main className="min-h-screen bg-gradient-to-br from-secondary/5 via-transparent to-accent/5 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
            🎬 Text to Video
          </h1>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <form onSubmit={handleGenerate} className="card space-y-6">
                <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
                  <p className="text-sm text-blue-800 dark:text-blue-300">
                    ⏱️ Video generation takes 2-5 minutes. Task will run in the
                    background.
                  </p>
                </div>

                <div>
                  <label className="label">Prompt</label>
                  <textarea
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Describe the video you want to generate..."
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

                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <label className="label">Frames: {numFrames}</label>
                    <input
                      type="range"
                      min="8"
                      max="120"
                      value={numFrames}
                      onChange={(e) => setNumFrames(Number(e.target.value))}
                      className="w-full"
                      disabled={isLoading}
                    />
                    <p className="text-xs text-gray-500 mt-1">8-120</p>
                  </div>
                  <div>
                    <label className="label">FPS: {fps}</label>
                    <input
                      type="range"
                      min="1"
                      max="30"
                      value={fps}
                      onChange={(e) => setFps(Number(e.target.value))}
                      className="w-full"
                      disabled={isLoading}
                    />
                    <p className="text-xs text-gray-500 mt-1">1-30</p>
                  </div>
                  <div>
                    <label className="label">
                      Duration: {duration.toFixed(1)}s
                    </label>
                    <input
                      type="range"
                      min="0.5"
                      max="10"
                      step="0.5"
                      value={duration}
                      onChange={(e) => setDuration(Number(e.target.value))}
                      className="w-full"
                      disabled={isLoading}
                    />
                    <p className="text-xs text-gray-500 mt-1">0.5-10s</p>
                  </div>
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
                    "Generate Video"
                  )}
                </button>
              </form>
            </div>

            <div className="space-y-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Video Queue
              </h2>
              {videoTasks.length === 0 ? (
                <div className="card text-center py-8 text-gray-500">
                  No videos yet
                </div>
              ) : (
                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  {videoTasks.map((task) => (
                    <TaskCard key={task.id} task={task} onRemove={removeTask}>
                      {task.result?.file_path &&
                        task.status === "completed" && (
                          <video
                            src={`${process.env.NEXT_PUBLIC_API_URL}/${task.result.file_path}`}
                            controls
                            className="w-full h-32 bg-black rounded-lg"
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
