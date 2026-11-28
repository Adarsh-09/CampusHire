import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import DashboardLayout from "./components/layout/DashboardLayout";
import ProtectedRoute, { PublicOnly } from "./components/routing/ProtectedRoute";
import { useAuth } from "./context/AuthContext";
import { PageLoading } from "./components/ui";
import Login from "./pages/Login";
import Register from "./pages/Register";
const Landing = lazy(() => import("./pages/Landing"));
import Dashboard from "./pages/Dashboard";
import Students from "./pages/Students";
import Companies from "./pages/Companies";
import CompanyProfile from "./pages/CompanyProfile";
import Jobs from "./pages/Jobs";
import Eligibility from "./pages/Eligibility";
import Applications from "./pages/Applications";
import Placements from "./pages/Placements";
import Reports from "./pages/Reports";
import Resume from "./pages/Resume";
import Profile from "./pages/Profile";
import Unauthorized from "./pages/Unauthorized";
import NotFound from "./pages/NotFound";

/** Public marketing home: guests see the landing page, signed-in users go to the app. */
function Home() {
  const { user, loading } = useAuth();
  if (loading) return <PageLoading />;
  if (user) return <Navigate to="/dashboard" replace />;
  return (
    <Suspense fallback={<div className="min-h-screen bg-[#050507]" />}>
      <Landing />
    </Suspense>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route
        path="/login"
        element={
          <PublicOnly>
            <Login />
          </PublicOnly>
        }
      />
      <Route
        path="/register"
        element={
          <PublicOnly>
            <Register />
          </PublicOnly>
        }
      />

      <Route path="/unauthorized" element={<Unauthorized />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />

          <Route
            path="/students"
            element={
              <ProtectedRoute roles={["admin"]}>
                <Students />
              </ProtectedRoute>
            }
          />
          <Route
            path="/companies"
            element={
              <ProtectedRoute roles={["admin"]}>
                <Companies />
              </ProtectedRoute>
            }
          />
          <Route
            path="/company-profile"
            element={
              <ProtectedRoute roles={["company"]}>
                <CompanyProfile />
              </ProtectedRoute>
            }
          />
          <Route path="/jobs" element={<Jobs />} />
          <Route path="/eligibility" element={<Eligibility />} />
          <Route path="/applications" element={<Applications />} />
          <Route path="/placements" element={<Placements />} />
          <Route
            path="/reports"
            element={
              <ProtectedRoute roles={["admin"]}>
                <Reports />
              </ProtectedRoute>
            }
          />
          <Route
            path="/resume"
            element={
              <ProtectedRoute roles={["student"]}>
                <Resume />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute roles={["admin", "student"]}>
                <Profile />
              </ProtectedRoute>
            }
          />
        </Route>
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
