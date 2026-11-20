import axios from "axios";
import {
  MOCK_ADMIN_ANALYTICS,
  MOCK_APPLICATIONS,
  MOCK_COMPANIES,
  MOCK_COMPANY_ANALYTICS,
  MOCK_META,
  MOCK_OVERVIEW,
  MOCK_PLACEMENTS,
  MOCK_REPORTS,
  MOCK_STUDENT_ANALYTICS,
  MOCK_STUDENTS,
} from "./mockData";

const TOKEN_KEY = "campushire_token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

function getMockPayload(url = "", method = "get") {
  const cleanUrl = url.toLowerCase();
  const normalizedMethod = (method || "get").toLowerCase();

  if (normalizedMethod === "post" || normalizedMethod === "put" || normalizedMethod === "delete") {
    if (cleanUrl.includes("/auth/logout")) {
      return { message: "Signed out successfully." };
    }
    return { message: "Action saved in preview mode.", success: true };
  }

  if (cleanUrl.includes("/auth/me")) {
    const storedUser = JSON.parse(localStorage.getItem("campushire_user") || "null");
    return (
      storedUser || {
        id: 1,
        full_name: "Dr. Priya Raman",
        role: "admin",
        email: "admin@campushire.edu",
      }
    );
  }
  if (cleanUrl.includes("/analytics/admin")) return MOCK_ADMIN_ANALYTICS;
  if (cleanUrl.includes("/analytics/student")) return MOCK_STUDENT_ANALYTICS;
  if (cleanUrl.includes("/analytics/company")) return MOCK_COMPANY_ANALYTICS;
  if (cleanUrl.includes("/analytics/reports")) return MOCK_REPORTS;
  if (cleanUrl.includes("/public/overview")) return MOCK_OVERVIEW;
  if (cleanUrl.includes("/jobs")) return MOCK_OVERVIEW.roles;
  if (cleanUrl.includes("/meta")) return MOCK_META;
  if (cleanUrl.includes("/companies/me")) return MOCK_COMPANY_ANALYTICS.company;
  if (cleanUrl.includes("/companies")) return MOCK_COMPANIES;
  if (cleanUrl.includes("/students/me")) return MOCK_STUDENT_ANALYTICS.student;
  if (cleanUrl.includes("/students")) return MOCK_STUDENTS;
  if (cleanUrl.includes("/applications")) return MOCK_APPLICATIONS;
  if (cleanUrl.includes("/placements")) return MOCK_PLACEMENTS;

  return null;
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api",
  headers: { "Content-Type": "application/json" },
  timeout: 4000,
});

api.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) config.headers.Authorization = `Bearer ${token}`;

  // If in 1-Click Demo session, serve mock responses directly with zero network delay
  if (token === "demo-preview-token" && !config.url?.includes("/auth/login")) {
    const mockData = getMockPayload(config.url, config.method);
    if (mockData !== null) {
      config.adapter = () =>
        Promise.resolve({
          data: { success: true, data: mockData },
          status: 200,
          statusText: "OK",
          headers: { "content-type": "application/json" },
          config,
        });
    }
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const payload = error.response?.data?.error;
    const isLogin = error.config?.url?.includes("/auth/login");
    const isDemoSession = tokenStore.get() === "demo-preview-token";

    if (status === 401 && !isLogin && !isDemoSession) {
      tokenStore.clear();
      window.dispatchEvent(new Event("campushire:unauthorized"));
    }

    const message =
      payload?.message ||
      (error.code === "ECONNABORTED"
        ? "The server took too long to respond. Please try again."
        : "Something went wrong. Please try again.");

    const normalized = new Error(message);
    normalized.status = status;
    normalized.code = payload?.code;
    normalized.details = payload?.details;
    normalized.config = error.config;
    throw normalized;
  }
);

export function getErrorMessage(error) {
  if (!error) return "Something went wrong.";
  if (error.details?.reasons?.length) {
    return `${error.message} ${error.details.reasons.join(" ")}`;
  }
  return error.message || "Something went wrong.";
}

export default api;
