"use client";

import { useMemo, useState } from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from "recharts";
import { TrendingUp, AlertTriangle, Activity, Download, ArrowUpRight, ArrowDownRight } from "lucide-react";

type ResultsDashboardProps = {
  results: any;
};

export default function ResultsDashboard({ results }: ResultsDashboardProps) {
  const { metrics, equity_curve, trade_logs, top_winners, top_losers } = results;
  const [activeTab, setActiveTab] = useState<"charts" | "trades" | "winners">("charts");

  const formattedData = useMemo(() => {
    return equity_curve.map((d: any) => ({
      ...d,
      date: new Date(d.date).toLocaleDateString("en-IN", { month: "short", year: "2-digit" }),
      drawdownPct: d.drawdown * 100,
    }));
  }, [equity_curve]);

  const handleExportCSV = () => {
    if (!trade_logs || trade_logs.length === 0) return;
    
    const headers = ["Date,Ticker,Weight,Shares,Price"];
    const rows = trade_logs.map((log: any) => 
      `${log.date},${log.ticker},${log.weight},${log.shares},${log.price}`
    );
    const csvContent = "data:text/csv;charset=utf-8," + headers.concat(rows).join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "backtest_trades.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6 flex flex-col h-full">
      <div className="flex justify-between items-center border-b border-[var(--border)] pb-4">
        <h2 className="text-xl font-semibold">Simulation Results</h2>
        <button 
          onClick={handleExportCSV}
          className="flex items-center gap-2 text-sm bg-[var(--secondary)] hover:bg-slate-600 px-3 py-1.5 rounded-lg transition-colors"
        >
          <Download className="w-4 h-4" /> Export CSV
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-[var(--background)] p-4 rounded-xl border border-[var(--border)] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-[var(--secondary-foreground)]">CAGR</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <p className="text-2xl font-bold">{(metrics.cagr * 100).toFixed(2)}%</p>
        </div>
        <div className="bg-[var(--background)] p-4 rounded-xl border border-[var(--border)] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-[var(--secondary-foreground)]">Max Drawdown</span>
            <AlertTriangle className="w-4 h-4 text-red-400" />
          </div>
          <p className="text-2xl font-bold text-red-400">{(metrics.max_drawdown * 100).toFixed(2)}%</p>
        </div>
        <div className="bg-[var(--background)] p-4 rounded-xl border border-[var(--border)] shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-[var(--secondary-foreground)]">Sharpe Ratio</span>
            <Activity className="w-4 h-4 text-blue-400" />
          </div>
          <p className="text-2xl font-bold">{metrics.sharpe_ratio.toFixed(2)}</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-4 border-b border-[var(--border)] pb-2">
        <button onClick={() => setActiveTab("charts")} className={`pb-2 px-2 text-sm font-medium transition-colors border-b-2 ${activeTab === 'charts' ? 'border-[var(--primary)] text-[var(--foreground)]' : 'border-transparent text-gray-400 hover:text-gray-200'}`}>Charts</button>
        <button onClick={() => setActiveTab("trades")} className={`pb-2 px-2 text-sm font-medium transition-colors border-b-2 ${activeTab === 'trades' ? 'border-[var(--primary)] text-[var(--foreground)]' : 'border-transparent text-gray-400 hover:text-gray-200'}`}>Execution Logs</button>
        <button onClick={() => setActiveTab("winners")} className={`pb-2 px-2 text-sm font-medium transition-colors border-b-2 ${activeTab === 'winners' ? 'border-[var(--primary)] text-[var(--foreground)]' : 'border-transparent text-gray-400 hover:text-gray-200'}`}>Top Performers</button>
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-hidden flex flex-col">
        {activeTab === "charts" && (
          <div className="space-y-6 flex-1">
            <div className="h-[250px] bg-[var(--background)] p-4 rounded-xl border border-[var(--border)]">
              <h3 className="text-sm font-medium text-[var(--secondary-foreground)] mb-2">Equity Curve (₹)</h3>
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={formattedData} margin={{ top: 5, right: 0, left: 20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorEquity" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="date" tick={{fontSize: 10, fill: '#64748b'}} tickLine={false} axisLine={false} minTickGap={30} />
                  <YAxis tick={{fontSize: 10, fill: '#64748b'}} tickLine={false} axisLine={false} domain={['auto', 'auto']} tickFormatter={(v) => `₹${(v/1000).toFixed(0)}k`} />
                  <Tooltip 
                    contentStyle={{backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', fontSize: '12px'}}
                    itemStyle={{color: '#fff'}}
                  />
                  <Area type="monotone" dataKey="equity" stroke="#3b82f6" strokeWidth={2} fillOpacity={1} fill="url(#colorEquity)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
            
            <div className="h-[150px] bg-[var(--background)] p-4 rounded-xl border border-[var(--border)]">
              <h3 className="text-sm font-medium text-[var(--secondary-foreground)] mb-2">Drawdown (%)</h3>
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={formattedData} margin={{ top: 5, right: 0, left: 20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorDd" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="date" hide />
                  <YAxis tick={{fontSize: 10, fill: '#64748b'}} tickLine={false} axisLine={false} domain={['auto', 0]} />
                  <Tooltip 
                    contentStyle={{backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', fontSize: '12px'}}
                  />
                  <Area type="monotone" dataKey="drawdownPct" stroke="#ef4444" strokeWidth={1} fillOpacity={1} fill="url(#colorDd)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === "trades" && (
          <div className="bg-[var(--background)] rounded-xl border border-[var(--border)] overflow-hidden flex-1 flex flex-col">
            <div className="overflow-y-auto max-h-[420px] custom-scrollbar">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-[var(--secondary-foreground)] uppercase bg-[var(--secondary)] sticky top-0">
                  <tr>
                    <th className="px-4 py-3">Date</th>
                    <th className="px-4 py-3">Ticker</th>
                    <th className="px-4 py-3">Action</th>
                    <th className="px-4 py-3">Shares</th>
                    <th className="px-4 py-3">Price</th>
                  </tr>
                </thead>
                <tbody>
                  {trade_logs.slice(0, 100).map((log: any, idx: number) => (
                    <tr key={idx} className="border-b border-[var(--border)] hover:bg-slate-800/50">
                      <td className="px-4 py-2">{log.date}</td>
                      <td className="px-4 py-2 font-medium">{log.ticker}</td>
                      <td className="px-4 py-2">
                        {log.shares > 0 ? (
                          <span className="text-emerald-400 bg-emerald-400/10 px-2 py-0.5 rounded text-xs">BUY</span>
                        ) : (
                          <span className="text-red-400 bg-red-400/10 px-2 py-0.5 rounded text-xs">SELL</span>
                        )}
                      </td>
                      <td className="px-4 py-2">{Math.abs(log.shares).toFixed(2)}</td>
                      <td className="px-4 py-2">₹{log.price.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="p-2 text-xs text-center text-gray-500 bg-slate-900 border-t border-[var(--border)]">
              Showing top 100 recent trades. Export CSV for full log.
            </div>
          </div>
        )}

        {activeTab === "winners" && (
          <div className="grid grid-cols-2 gap-6 flex-1">
            <div className="space-y-3">
              <h3 className="text-sm font-medium text-emerald-400 flex items-center gap-2"><ArrowUpRight className="w-4 h-4"/> Top Winners</h3>
              <div className="bg-[var(--background)] rounded-xl border border-[var(--border)] overflow-hidden">
                {top_winners.map((w: any, i: number) => (
                  <div key={i} className="flex justify-between p-3 border-b border-[var(--border)] last:border-0 hover:bg-slate-800/50">
                    <span className="font-medium">{w.ticker}</span>
                    <span className="text-emerald-400">+{(w.return * 100).toFixed(2)}%</span>
                  </div>
                ))}
                {top_winners.length === 0 && <div className="p-4 text-center text-gray-500 text-sm">No data</div>}
              </div>
            </div>
            <div className="space-y-3">
              <h3 className="text-sm font-medium text-red-400 flex items-center gap-2"><ArrowDownRight className="w-4 h-4"/> Top Losers</h3>
              <div className="bg-[var(--background)] rounded-xl border border-[var(--border)] overflow-hidden">
                {top_losers.map((w: any, i: number) => (
                  <div key={i} className="flex justify-between p-3 border-b border-[var(--border)] last:border-0 hover:bg-slate-800/50">
                    <span className="font-medium">{w.ticker}</span>
                    <span className="text-red-400">{(w.return * 100).toFixed(2)}%</span>
                  </div>
                ))}
                {top_losers.length === 0 && <div className="p-4 text-center text-gray-500 text-sm">No data</div>}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
