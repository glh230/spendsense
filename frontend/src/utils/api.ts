/**
 * Axios API client for SpendSense backend.
 * Automatically injects JWT from localStorage.
 */
import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

// Inject auth token
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Redirect to /login on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

export default api;

// --- Typed API helpers ---

export interface Transaction {
  id: number;
  date: string;
  description: string;
  amount: number;
  type: string;
  category: string | null;
  subcategory: string | null;
  is_anomaly: boolean;
  anomaly_reason: string | null;
  source_file: string | null;
}

export interface Summary {
  total_transactions: number;
  total_expenses: number;
  total_income: number;
  net: number;
  date_range: string;
  top_categories: Record<string, number>;
  monthly_trend: { month: string; amount: number }[];
  anomalies: {
    id: number;
    date: string;
    description: string;
    amount: number;
    category: string;
    anomaly_reason: string;
  }[];
}

export interface Budget {
  id: number;
  category: string;
  monthly_limit: number;
  month: number;
  year: number;
}

export const authApi = {
  register: (email: string, password: string, full_name?: string) =>
    api.post("/auth/register", { email, password, full_name }),
  login: (email: string, password: string) => {
    const form = new URLSearchParams({ username: email, password });
    return api.post("/auth/login", form, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  },
  me: () => api.get("/auth/me"),
};

export const transactionApi = {
  upload: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return api.post("/transactions/upload", fd, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  list: (params?: { category?: string; anomalies_only?: boolean }) =>
    api.get<Transaction[]>("/transactions/", { params }),
  summary: () => api.get<Summary>("/transactions/summary"),
  delete: (id: number) => api.delete(`/transactions/${id}`),
};

export const budgetApi = {
  list: () => api.get<Budget[]>("/budgets/"),
  create: (data: Omit<Budget, "id">) => api.post<Budget>("/budgets/", data),
  delete: (id: number) => api.delete(`/budgets/${id}`),
};

export const chatApi = {
  send: (message: string) => api.post("/chat/", { message }),
  history: () => api.get("/chat/history"),
  clear: () => api.delete("/chat/history"),
};
