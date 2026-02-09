"use client";

import React, { useEffect } from "react";
import Link from "next/link";
import { FiArrowRight, FiCheck } from "react-icons/fi";
import { MODELS } from "@/lib/constants";
import { Navbar, Alert } from "@/components";
import { healthCheck } from "@/lib/api";
import { useState } from "react";

export default function Home() {
  const [apiStatus, setApiStatus] = useState<"loading" | "ok" | "error">(
    "loading",
  );

  useEffect(() => {
    const checkApi = async () => {
      try {
        await healthCheck();
        setApiStatus("ok");
      } catch (error) {
        setApiStatus("error");
      }
    };
    checkApi();
  }, []);

  return (
    <>
      <Navbar />
      <main className="min-h-screen bg-gradient-to-br from-primary/5 via-secondary/5 to-accent/5 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
          {/* Header */}
          <div className="text-center space-y-4">
            <h1 className="text-4xl sm:text-5xl font-bold text-gray-900 dark:text-white">
              🤖 Multimodal AI System
            </h1>
            <p className="text-xl text-gray-600 dark:text-gray-400">
              Generate images, videos, and extract text using state-of-the-art
              AI
            </p>
          </div>

          {/* API Status */}
          {apiStatus !== "ok" && (
            <Alert
              type={apiStatus === "loading" ? "info" : "error"}
              title={
                apiStatus === "loading"
                  ? "Connecting..."
                  : "API Connection Error"
              }
              message={
                apiStatus === "error"
                  ? "Cannot reach the API server. Make sure it's running on http://localhost:8000"
                  : "Connecting to API..."
              }
              autoClose={0}
            />
          )}

          {/* Features Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {Object.entries(MODELS).map(([key, model]) => (
              <Link
                key={key}
                href={model.route}
                className="card hover:shadow-lg hover:scale-105 transition-all duration-200 cursor-pointer"
              >
                <div className="space-y-4">
                  <div className="text-5xl">{model.icon}</div>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                      {model.name}
                    </h3>
                    <p className="text-sm text-gray-600 dark:text-gray-400 mt-2">
                      {model.description}
                    </p>
                  </div>
                  <div className="flex items-center text-primary font-semibold">
                    Get Started
                    <FiArrowRight className="ml-2" />
                  </div>
                </div>
              </Link>
            ))}
          </div>

          {/* Features List */}
          <div className="card space-y-4">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
              🚀 Key Features
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[
                "Generate stunning images from text descriptions",
                "Transform existing images with AI magic",
                "Create videos from text prompts",
                "Extract and understand text from images",
                "Advanced parameter controls",
                "Real-time task tracking",
                "Fast processing with GPU support",
                "Production-ready API",
              ].map((feature, i) => (
                <div key={i} className="flex items-center gap-3">
                  <FiCheck className="w-5 h-5 text-green-500 flex-shrink-0" />
                  <span className="text-gray-700 dark:text-gray-300">
                    {feature}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* API Documentation */}
          <div className="card space-y-4 border-2 border-primary/20">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
              📚 API Documentation
            </h2>
            <p className="text-gray-600 dark:text-gray-400">
              Full interactive API documentation is available at:
            </p>
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-block btn-primary"
            >
              Open API Docs (Swagger UI)
            </a>
          </div>
        </div>
      </main>
    </>
  );
}
