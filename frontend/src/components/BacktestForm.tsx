"use client";

import { useState } from "react";
import { Plus, Trash2, Play } from "lucide-react";

type BacktestFormProps = {
  onSubmit: (config: any) => void;
  isLoading: boolean;
};

export default function BacktestForm({ onSubmit, isLoading }: BacktestFormProps) {
  const [startDate, setStartDate] = useState("2022-01-01");
  const [endDate, setEndDate] = useState(new Date().toISOString().split("T")[0]);
  const [rebalanceFreq, setRebalanceFreq] = useState("quarterly");
  const [portfolioSize, setPortfolioSize] = useState(20);
  const [sizingMethod, setSizingMethod] = useState("equal");
  
  const [filters, setFilters] = useState<any[]>([]);
  const [rankers, setRankers] = useState<any[]>([{ metric: "roe", order: "descending" }]);

  const handleAddFilter = () => {
    setFilters([...filters, { metric: "market_cap", operator: ">", value: 1000 }]);
  };

  const handleRemoveFilter = (index: number) => {
    setFilters(filters.filter((_, i) => i !== index));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      start_date: startDate,
      end_date: endDate,
      rebalance_frequency: rebalanceFreq,
      portfolio_size: portfolioSize,
      sizing_method: sizingMethod,
      filters,
      ranking: rankers,
      initial_capital: 100000,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-1">
          <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider">Start Date</label>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="w-full bg-[var(--input)] border border-[var(--border)] rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[var(--primary)] transition-all"
            required
          />
        </div>
        <div className="space-y-1">
          <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider">End Date</label>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="w-full bg-[var(--input)] border border-[var(--border)] rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[var(--primary)] transition-all"
            required
          />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-1">
          <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider">Rebalance</label>
          <select
            value={rebalanceFreq}
            onChange={(e) => setRebalanceFreq(e.target.value)}
            className="w-full bg-[var(--input)] border border-[var(--border)] rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[var(--primary)] transition-all"
          >
            <option value="monthly">Monthly</option>
            <option value="quarterly">Quarterly</option>
            <option value="yearly">Yearly</option>
          </select>
        </div>
        <div className="space-y-1">
          <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider">Portfolio Size</label>
          <input
            type="number"
            value={portfolioSize}
            onChange={(e) => setPortfolioSize(Number(e.target.value))}
            min="1"
            className="w-full bg-[var(--input)] border border-[var(--border)] rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[var(--primary)] transition-all"
          />
        </div>
      </div>

      <div className="space-y-1">
        <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider">Sizing Method</label>
        <select
          value={sizingMethod}
          onChange={(e) => setSizingMethod(e.target.value)}
          className="w-full bg-[var(--input)] border border-[var(--border)] rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[var(--primary)] transition-all"
        >
          <option value="equal">Equal Weighted</option>
          <option value="market_cap">Market Cap Weighted</option>
        </select>
      </div>

      <div className="pt-4 border-t border-[var(--border)]">
        <div className="flex justify-between items-center mb-3">
          <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider">Filters</label>
          <button
            type="button"
            onClick={handleAddFilter}
            className="text-xs flex items-center gap-1 text-[var(--primary)] hover:text-blue-400 transition-colors"
          >
            <Plus className="w-3 h-3" /> Add
          </button>
        </div>
        <div className="space-y-2">
          {filters.length === 0 && <p className="text-xs text-gray-500 italic">No filters applied (Full Universe)</p>}
          {filters.map((f, i) => (
            <div key={i} className="flex gap-2 items-center">
              <select
                value={f.metric}
                onChange={(e) => {
                  const newF = [...filters];
                  newF[i].metric = e.target.value;
                  setFilters(newF);
                }}
                className="flex-1 bg-[var(--input)] border border-[var(--border)] rounded-md px-2 py-1.5 text-xs"
              >
                <option value="market_cap">Mkt Cap (Cr)</option>
                <option value="roce">ROCE (%)</option>
                <option value="roe">ROE (%)</option>
                <option value="pat">PAT (Cr)</option>
                <option value="pe_ratio">P/E Ratio</option>
              </select>
              <select
                value={f.operator}
                onChange={(e) => {
                  const newF = [...filters];
                  newF[i].operator = e.target.value;
                  setFilters(newF);
                }}
                className="w-14 bg-[var(--input)] border border-[var(--border)] rounded-md px-2 py-1.5 text-xs text-center"
              >
                <option value=">">&gt;</option>
                <option value="<">&lt;</option>
                <option value=">=">&ge;</option>
              </select>
              <input
                type="number"
                value={f.value}
                onChange={(e) => {
                  const newF = [...filters];
                  newF[i].value = Number(e.target.value);
                  setFilters(newF);
                }}
                className="flex-1 bg-[var(--input)] border border-[var(--border)] rounded-md px-2 py-1.5 text-xs"
              />
              <button type="button" onClick={() => handleRemoveFilter(i)} className="text-red-400 hover:text-red-300 p-1">
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="pt-4 border-t border-[var(--border)]">
        <label className="text-xs font-medium text-[var(--secondary-foreground)] uppercase tracking-wider block mb-3">Ranking Criteria</label>
        {rankers.map((r, i) => (
          <div key={i} className="flex gap-2 items-center mb-2">
            <select
              value={r.metric}
              onChange={(e) => {
                const newR = [...rankers];
                newR[i].metric = e.target.value;
                setRankers(newR);
              }}
              className="flex-1 bg-[var(--input)] border border-[var(--border)] rounded-md px-2 py-1.5 text-xs"
            >
              <option value="roe">ROE</option>
              <option value="roce">ROCE</option>
              <option value="pe_ratio">P/E Ratio</option>
              <option value="market_cap">Market Cap</option>
            </select>
            <select
              value={r.order}
              onChange={(e) => {
                const newR = [...rankers];
                newR[i].order = e.target.value;
                setRankers(newR);
              }}
              className="flex-1 bg-[var(--input)] border border-[var(--border)] rounded-md px-2 py-1.5 text-xs"
            >
              <option value="descending">Descending (Highest first)</option>
              <option value="ascending">Ascending (Lowest first)</option>
            </select>
          </div>
        ))}
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="w-full mt-6 bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] hover:from-blue-600 hover:to-violet-600 text-white font-semibold py-3 px-4 rounded-xl shadow-lg hover:shadow-blue-500/25 flex items-center justify-center gap-2 transition-all transform active:scale-[0.98]"
      >
        {isLoading ? (
          <span className="animate-pulse">Running Simulation...</span>
        ) : (
          <>
            <Play className="w-5 h-5 fill-current" />
            Run Backtest
          </>
        )}
      </button>
    </form>
  );
}
