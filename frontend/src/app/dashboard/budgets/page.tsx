"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { budgetApi, Budget } from "@/utils/api";
import toast from "react-hot-toast";
import { Plus, Trash2 } from "lucide-react";

const CATEGORIES = [
  "Groceries", "Dining", "Transport", "Utilities", "Entertainment",
  "Health", "Shopping", "Finance", "Travel", "Education", "Subscriptions", "Other",
];

const now = new Date();

export default function BudgetsPage() {
  const qc = useQueryClient();
  const [form, setForm] = useState({
    category: "Dining",
    monthly_limit: "",
    month: now.getMonth() + 1,
    year: now.getFullYear(),
  });

  const { data: budgets = [] } = useQuery<Budget[]>({
    queryKey: ["budgets"],
    queryFn: () => budgetApi.list().then((r) => r.data),
  });

  const createMut = useMutation({
    mutationFn: (data: Omit<Budget, "id">) => budgetApi.create(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["budgets"] });
      toast.success("Budget saved");
      setForm((f) => ({ ...f, monthly_limit: "" }));
    },
    onError: () => toast.error("Failed to save budget"),
  });

  const deleteMut = useMutation({
    mutationFn: (id: number) => budgetApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["budgets"] }),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.monthly_limit) return;
    createMut.mutate({
      category: form.category,
      monthly_limit: parseFloat(form.monthly_limit),
      month: form.month,
      year: form.year,
    });
  };

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Budgets</h1>
      <p className="text-gray-500 text-sm mb-8">Set monthly spending limits per category.</p>

      {/* Create form */}
      <div className="card mb-8 max-w-lg">
        <h2 className="font-semibold text-gray-900 mb-4">New Budget</h2>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Category</label>
              <select
                className="input"
                value={form.category}
                onChange={(e) => setForm((f) => ({ ...f, category: e.target.value }))}
              >
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Monthly Limit ($)</label>
              <input
                type="number"
                className="input"
                placeholder="300"
                min="0"
                value={form.monthly_limit}
                onChange={(e) => setForm((f) => ({ ...f, monthly_limit: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Month</label>
              <select
                className="input"
                value={form.month}
                onChange={(e) => setForm((f) => ({ ...f, month: Number(e.target.value) }))}
              >
                {Array.from({ length: 12 }, (_, i) => (
                  <option key={i + 1} value={i + 1}>
                    {new Date(2000, i).toLocaleString("default", { month: "long" })}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Year</label>
              <input
                type="number"
                className="input"
                value={form.year}
                onChange={(e) => setForm((f) => ({ ...f, year: Number(e.target.value) }))}
              />
            </div>
          </div>
          <button type="submit" className="btn-primary flex items-center gap-2" disabled={createMut.isPending}>
            <Plus size={16} /> Set Budget
          </button>
        </form>
      </div>

      {/* Budget list */}
      {budgets.length === 0 ? (
        <div className="card text-center py-10 text-gray-400">No budgets set yet.</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {budgets.map((b) => (
            <div key={b.id} className="card flex items-center justify-between">
              <div>
                <p className="font-medium text-gray-900">{b.category}</p>
                <p className="text-sm text-gray-500">
                  {new Date(2000, b.month - 1).toLocaleString("default", { month: "long" })} {b.year}
                </p>
                <p className="text-lg font-bold text-green-700 mt-1">${b.monthly_limit.toFixed(2)}</p>
              </div>
              <button
                onClick={() => deleteMut.mutate(b.id)}
                className="text-gray-300 hover:text-red-500 transition-colors"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
