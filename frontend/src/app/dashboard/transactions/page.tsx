"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { transactionApi, Transaction } from "@/utils/api";
import toast from "react-hot-toast";
import { Trash2, AlertTriangle } from "lucide-react";

const CATEGORIES = [
  "", "Groceries", "Dining", "Transport", "Utilities", "Entertainment",
  "Health", "Shopping", "Finance", "Travel", "Education", "Income", "Subscriptions", "Other",
];

export default function TransactionsPage() {
  const qc = useQueryClient();
  const [category, setCategory] = useState("");
  const [anomaliesOnly, setAnomaliesOnly] = useState(false);

  const { data: transactions = [], isLoading } = useQuery<Transaction[]>({
    queryKey: ["transactions", category, anomaliesOnly],
    queryFn: () =>
      transactionApi.list({ category: category || undefined, anomalies_only: anomaliesOnly }).then((r) => r.data),
  });

  const deleteMut = useMutation({
    mutationFn: (id: number) => transactionApi.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["transactions"] });
      qc.invalidateQueries({ queryKey: ["summary"] });
      toast.success("Deleted");
    },
  });

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Transactions</h1>

      {/* Filters */}
      <div className="flex gap-3 mb-5 flex-wrap">
        <select
          className="input w-auto"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        >
          <option value="">All Categories</option>
          {CATEGORIES.filter(Boolean).map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <label className="flex items-center gap-2 text-sm text-gray-600 bg-white border border-gray-200 rounded-lg px-3 py-2 cursor-pointer">
          <input
            type="checkbox"
            checked={anomaliesOnly}
            onChange={(e) => setAnomaliesOnly(e.target.checked)}
            className="accent-green-600"
          />
          Anomalies only
        </label>
      </div>

      {isLoading ? (
        <div className="text-gray-400 text-sm">Loading…</div>
      ) : transactions.length === 0 ? (
        <div className="card text-center py-12 text-gray-400">No transactions found.</div>
      ) : (
        <div className="card overflow-hidden p-0">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                {["Date", "Description", "Category", "Amount", ""].map((h) => (
                  <th key={h} className="text-left px-4 py-3 font-medium text-gray-500">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {transactions.map((t) => (
                <tr key={t.id} className={`hover:bg-gray-50 ${t.is_anomaly ? "bg-yellow-50" : ""}`}>
                  <td className="px-4 py-3 text-gray-500">{t.date}</td>
                  <td className="px-4 py-3 text-gray-900 max-w-xs truncate">
                    {t.is_anomaly && <AlertTriangle size={13} className="inline text-yellow-500 mr-1" />}
                    {t.description}
                  </td>
                  <td className="px-4 py-3">
                    <span className="px-2 py-0.5 bg-gray-100 rounded-full text-gray-600 text-xs">{t.category || "Other"}</span>
                  </td>
                  <td className={`px-4 py-3 font-medium ${t.type === "income" ? "text-green-600" : "text-red-600"}`}>
                    {t.type === "income" ? "+" : ""}${Math.abs(t.amount).toFixed(2)}
                  </td>
                  <td className="px-4 py-3">
                    <button
                      onClick={() => deleteMut.mutate(t.id)}
                      className="text-gray-300 hover:text-red-500 transition-colors"
                    >
                      <Trash2 size={14} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
