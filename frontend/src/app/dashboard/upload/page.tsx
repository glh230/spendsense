"use client";
import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { Upload, CheckCircle, AlertCircle, FileText } from "lucide-react";
import { transactionApi } from "@/utils/api";

export default function UploadPage() {
  const qc = useQueryClient();
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<null | { imported: number; anomalies_flagged: number; message: string }>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;
    setUploading(true);
    setResult(null);
    try {
      const res = await transactionApi.upload(file);
      setResult(res.data);
      toast.success(res.data.message);
      qc.invalidateQueries({ queryKey: ["summary"] });
      qc.invalidateQueries({ queryKey: ["transactions"] });
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  }, [qc]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "text/csv": [".csv"] },
    maxFiles: 1,
    disabled: uploading,
  });

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Upload Statement</h1>
      <p className="text-gray-500 text-sm mb-8">
        Upload a bank statement CSV. Transactions will be auto-categorized and analyzed for anomalies.
      </p>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-colors ${
          isDragActive ? "border-green-500 bg-green-50" : "border-gray-200 hover:border-green-400 hover:bg-gray-50"
        } ${uploading ? "opacity-50 cursor-not-allowed" : ""}`}
      >
        <input {...getInputProps()} />
        <Upload size={40} className="mx-auto mb-4 text-gray-300" />
        {uploading ? (
          <p className="text-gray-600 font-medium">Importing transactions…</p>
        ) : isDragActive ? (
          <p className="text-green-600 font-medium">Drop the CSV here</p>
        ) : (
          <>
            <p className="text-gray-700 font-medium">Drag & drop a CSV, or click to browse</p>
            <p className="text-gray-400 text-sm mt-1">Supports most bank export formats · Max 10 MB</p>
          </>
        )}
      </div>

      {result && (
        <div className="mt-6 card bg-green-50 border border-green-100">
          <div className="flex items-start gap-3">
            <CheckCircle size={22} className="text-green-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-medium text-green-900">{result.message}</p>
              <p className="text-sm text-green-700 mt-1">
                {result.anomalies_flagged > 0
                  ? `⚠️ ${result.anomalies_flagged} anomalies flagged — check the Anomalies tab.`
                  : "✅ No anomalies detected."}
              </p>
            </div>
          </div>
        </div>
      )}

      <div className="mt-8 card">
        <h2 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <FileText size={16} />
          Supported CSV formats
        </h2>
        <ul className="text-sm text-gray-600 space-y-1.5">
          <li>✅ <strong>Standard:</strong> Date, Description, Amount</li>
          <li>✅ <strong>Debit/Credit split:</strong> Date, Memo, Debit, Credit</li>
          <li>✅ <strong>Date formats:</strong> MM/DD/YYYY, YYYY-MM-DD, DD/MM/YYYY, and more</li>
          <li>✅ <strong>Currency:</strong> $, commas, parentheses for negatives</li>
          <li>✅ <strong>Sources:</strong> Chase, Bank of America, Wells Fargo, Citi, and most major banks</li>
        </ul>
      </div>
    </div>
  );
}
