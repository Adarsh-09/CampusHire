import { useCallback, useEffect, useRef, useState } from "react";
import { tokenStore } from "./api";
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

function resolveFallback(err) {
  const isDemo = tokenStore.get() === "demo-preview-token" || !err?.status || err?.status >= 500;
  if (!isDemo) return null;

  const url = String(err?.config?.url || err?.url || "");
  if (url.includes("/analytics/admin")) return MOCK_ADMIN_ANALYTICS;
  if (url.includes("/analytics/student")) return MOCK_STUDENT_ANALYTICS;
  if (url.includes("/analytics/company")) return MOCK_COMPANY_ANALYTICS;
  if (url.includes("/analytics/reports")) return MOCK_REPORTS;
  if (url.includes("/public/overview")) return MOCK_OVERVIEW;
  if (url.includes("/jobs")) return MOCK_OVERVIEW.roles;
  if (url.includes("/meta")) return MOCK_META;
  if (url.includes("/placements")) return MOCK_PLACEMENTS;
  if (url.includes("/applications")) return MOCK_APPLICATIONS;
  if (url.includes("/students/me")) return MOCK_STUDENT_ANALYTICS.student;
  if (url.includes("/students")) return MOCK_STUDENTS;
  if (url.includes("/companies/me")) return MOCK_COMPANY_ANALYTICS.company;
  if (url.includes("/companies")) return MOCK_COMPANIES;

  // Default fallback for analytics
  const storedUser = JSON.parse(localStorage.getItem("campushire_user") || "null");
  if (storedUser?.role === "admin") return MOCK_ADMIN_ANALYTICS;
  if (storedUser?.role === "student") return MOCK_STUDENT_ANALYTICS;
  if (storedUser?.role === "company") return MOCK_COMPANY_ANALYTICS;

  return null;
}

export default function useApi(fetcher, deps = [], { skip = false } = {}) {
  const [data, setData] = useState(null);
  const [meta, setMeta] = useState(null);
  const [loading, setLoading] = useState(!skip);
  const [error, setError] = useState(null);
  const [nonce, setNonce] = useState(0);
  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;

  const refetch = useCallback(() => setNonce((value) => value + 1), []);

  useEffect(() => {
    if (skip) {
      setLoading(false);
      return undefined;
    }
    let active = true;
    setLoading(true);
    setError(null);
    Promise.resolve(fetcherRef.current())
      .then((response) => {
        if (!active) return;
        const payload = response && response.data !== undefined ? response.data : response;
        if (
          payload &&
          typeof payload === "object" &&
          !Array.isArray(payload) &&
          "success" in payload &&
          "data" in payload
        ) {
          setData(payload.data);
          setMeta(payload.meta ?? null);
        } else {
          setData(payload);
          setMeta(response?.meta ?? null);
        }
      })
      .catch((err) => {
        if (!active) return;
        const fallback = resolveFallback(err);
        if (fallback) {
          setData(fallback);
          setError(null);
        } else {
          setError(err);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, nonce, skip]);

  return { data, meta, loading, error, refetch, setData };
}
