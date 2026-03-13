"use client";
import { useQuery } from "@tanstack/react-query";
import { transactionApi, Summary } from "@/utils/api";
import { AlertTriangle, CheckCircle } from "lucide-react";

export default function AnomaliesPage() {
  const { data: summary, isLoading } = useQuery<Summary>({
    queryKey: ["summary"],
    queryFn: () => transactionApi.summary().then((r) => r.data),
  });

  const anomalies = summary?.anomalies || [];

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Anomaly Detection</h1>
      <p className="text-gray-500 text-sm mb-8">
        Transactions that deviate significantly from your typical spending patterns.
      </p>

      {isLoading ? (
        <div className="text-gray-400 text-sm">Loading…</div>
      ) : anomalies.length === 0 ? (
        <div className="card text-center py-16">
          <CheckCircle size={40} className="mx-auto mb-3 text-green-400" />
          <p className="font-semibold text-gray-700">No anomalies detected</p>
          <p className="text-sm text-gray-400 mt-1">
            {summary?.total_transactions
              ? "Your spending patterns look normal."
              : "Upload a statement to detect anomalies."}
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          <p className="text-sm text-yellow-700 bg-yellow-50 border border-yellow-100 rounded-lg px-4 py-3">
            ⚠️ {anomalies.length} anomalous transaction{anomalies.length !== 1 ? "s" : ""} detected
          </p>
          {anomalies.map((a) => (
            <div key={a.id} className="card border-yellow-200 bg-yellow-50">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-start gap-3">
                  <AlertTriangle size={20} className="text-yellow-600 flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="font-medium text-gray-900">{a.description}</p>
                    <p className="text-xs text-gray-500 mt-0.5">{a.date} · {a.category}</p>
                    <p className="text-sm text-yellow-800 mt-2 bg-yellow-100 px-3 py-1.5 rounded-lg">
                      {a.anomaly_reason}
                    </p>
                  </div>
                </div>
                <span className="text-lg font-bold text-red-600 flex-shrink-0">
                  ${Math.abs(a.amount).toFixed(2)}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
