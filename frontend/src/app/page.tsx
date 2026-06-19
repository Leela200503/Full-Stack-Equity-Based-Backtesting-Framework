"use client";

import { useState } from "react";
import BacktestForm from "@/components/BacktestForm";
import ResultsDashboard from "@/components/ResultsDashboard";
import { Activity } from "lucide-react";

export default function Home() {
  const [results, setResults] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleRunBacktest = async (config: any) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await fetch("http://localhost:8000/api/backtest", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(config),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || "Failed to run backtest");
      }

      const data = await response.json();
      setResults(data);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "An unexpected error occurred");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--background)] text-[var(--foreground)] p-6">
      <header className="max-w-7xl mx-auto mb-8 flex items-center gap-3">
        <div className="p-3 bg-blue-500/10 rounded-xl border border-blue-500/20">
          <Activity className="w-8 h-8 text-blue-400" />
        </div>
        <div>
          <h1 className="text-3xl font-bold tracking-tight gradient-text">Qode Backtester</h1>
          <p className="text-[var(--secondary-foreground)] text-sm opacity-80">Equity-based Strategy Simulation Framework</p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-4 space-y-6">
          <div className="glass rounded-2xl p-6 shadow-xl">
            <h2 className="text-xl font-semibold mb-6 flex items-center gap-2 border-b border-[var(--border)] pb-4">
              Strategy Configuration
            </h2>
            <BacktestForm onSubmit={handleRunBacktest} isLoading={isLoading} />
            {error && (
              <div className="mt-4 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm">
                {error}
              </div>
            )}
          </div>
        </div>
        
        <div className="lg:col-span-8">
          <div className="glass rounded-2xl p-6 shadow-xl min-h-[600px]">
            {results ? (
              <ResultsDashboard results={results} />
            ) : (
              <div className="flex flex-col items-center justify-center h-full opacity-50 space-y-4">
                <Activity className="w-16 h-16 text-[var(--secondary)]" />
                <p>Configure parameters and run backtest to see results</p>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
