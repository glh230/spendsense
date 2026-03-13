"use client";
import { useQuery } from "@tanstack/react-query";
import { transactionApi, Summary } from "@/utils/api";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend,
} from "recharts";
import { TrendingUp, TrendingDown, DollarSign, AlertTriangle } from "lucide-react";

const COLORS = ["#22c55e", "#3b82f6", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4", "#f97316", "#ec4899"];

function StatCard({ icon: Icon, label, value, color }: { icon: any; label: string; value: string; color: string }) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${color}`}>
        <Icon size={22} className="text-white" />
      </div>
      <div>
        <p className="text-sm text-gray-500">{label}</p>
        <p className="text-xl font-bold text-gray-900">{value}</p>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { data: summary, isLoading } = useQuery<Summary>({
    queryKey: ["summary"],
    queryFn: () => transactionApi.summary().then((r) => r.data),
  });

  if (isLoading) return <div className="text-gray-400 text-sm">Loading dashboard…</div>;

  const pieData = Object.entries(summary?.top_categories || {}).map(([name, value]) => ({ name, value }));

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 text-sm mt-1">
          {summary?.date_range || "Upload a statement to get started"}
        </p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={DollarSign} label="Total Income" value={`$${(summary?.total_income || 0).toFixed(2)}`} color="bg-green-500" />
        <StatCard icon={TrendingDown} label="Total Expenses" value={`$${(summary?.total_expenses || 0).toFixed(2)}`} color="bg-red-500" />
        <StatCard
          icon={TrendingUp}
          label="Net"
          value={`$${(summary?.net || 0).toFixed(2)}`}
          color={(summary?.net || 0) >= 0 ? "bg-blue-500" : "bg-orange-500"}
        />
        <StatCard icon={AlertTriangle} label="Anomalies" value={String(summary?.anomalies?.length || 0)} color="bg-yellow-500" />
      </div>

      {/* Charts */}
      {summary?.total_transactions ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Monthly spending bar chart */}
          <div className="card">
            <h2 className="font-semibold text-gray-900 mb-4">Monthly Spending</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={summary.monthly_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `$${v}`} />
                <Tooltip formatter={(v: number) => [`$${v.toFixed(2)}`, "Spent"]} />
                <Bar dataKey="amount" fill="#22c55e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Category pie chart */}
          <div className="card">
            <h2 className="font-semibold text-gray-900 mb-4">Spending by Category</h2>
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                  {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Legend />
                <Tooltip formatter={(v: number) => `$${v.toFixed(2)}`} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      ) : (
        <div className="card text-center py-12 text-gray-400">
          <Upload size={40} className="mx-auto mb-3 opacity-40" />
          <p className="font-medium">No transactions yet</p>
          <p className="text-sm mt-1">Upload a bank statement CSV to see your insights</p>
        </div>
      )}

      {/* Recent anomalies */}
      {(summary?.anomalies?.length || 0) > 0 && (
        <div className="card">
          <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <AlertTriangle size={18} className="text-yellow-500" />
            Flagged Anomalies
          </h2>
          <div className="space-y-3">
            {summary!.anomalies.slice(0, 5).map((a) => (
              <div key={a.id} className="flex items-center justify-between p-3 bg-yellow-50 rounded-lg border border-yellow-100">
                <div>
                  <p className="text-sm font-medium text-gray-900">{a.description.slice(0, 50)}</p>
                  <p className="text-xs text-gray-500">{a.date} · {a.category}</p>
                  <p className="text-xs text-yellow-700 mt-0.5">{a.anomaly_reason}</p>
                </div>
                <span className="text-sm font-bold text-red-600">${Math.abs(a.amount).toFixed(2)}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function Upload({ size, className }: { size: number; className?: string }) {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} className={className}>
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><polyline points="17 8 12 3 7 8" /><line x1="12" y1="3" x2="12" y2="15" />
    </svg>
  );
}
