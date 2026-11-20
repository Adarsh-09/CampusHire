import { useAuth } from "../context/AuthContext";
import AdminDashboard from "./AdminDashboard";
import StudentDashboard from "./StudentDashboard";
import CompanyDashboard from "./CompanyDashboard";
import { EmptyState, Card } from "../components/ui";
import { ShieldAlert } from "lucide-react";

export default function Dashboard() {
  const { user } = useAuth();
  if (user?.role === "admin") return <AdminDashboard />;
  if (user?.role === "company") return <CompanyDashboard />;
  if (user?.role === "student") return <StudentDashboard />;
  return (
    <Card>
      <EmptyState
        icon={ShieldAlert}
        title="No workspace for this role"
        description="Your account does not have a dashboard assigned. Contact the placement cell."
      />
    </Card>
  );
}
