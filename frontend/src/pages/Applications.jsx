import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  ClipboardList,
  Download,
  Eye,
  Search,
  UserCheck,
  Video,
} from "lucide-react";
import api, { getErrorMessage } from "../lib/api";
import useApi from "../lib/useApi";
import useDebounced from "../lib/useDebounced";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { downloadCsv } from "../lib/download";
import { formatDate, formatPackage } from "../lib/format";
import {
  Avatar,
  Badge,
  Button,
  Card,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  PageHeader,
  SearchInput,
  StatCard,
  StatusBadge,
  TableSkeleton,
  TableWrap,
  Tabs,
  Td,
  Th,
} from "../components/ui";
import ApplicationDetailModal from "../components/applications/ApplicationDetailModal";

const STATUSES = ["Applied", "Under Review", "Shortlisted", "Interview", "Selected", "Rejected"];

export default function Applications() {
  const { user } = useAuth();
  const { toast } = useToast();
  const [search, setSearch] = useState("");
  const debounced = useDebounced(search);
  const [statusFilter, setStatusFilter] = useState("all");
  const [selected, setSelected] = useState(null);
  const [withdrawing, setWithdrawing] = useState(null);
  const [withdrawLoading, setWithdrawLoading] = useState(false);
  const isManager = user?.role === "admin" || user?.role === "company";

  const { data: applications, loading, error, refetch } = useApi(() =>
    api.get("/applications", { params: { per_page: 100 } })
  );

  const filtered = useMemo(() => {
    if (!applications) return [];
    return applications.filter((application) => {
      if (statusFilter !== "all" && application.status !== statusFilter) return false;
      if (!debounced || !isManager) return true;
      const term = debounced.toLowerCase();
      return (
        application.student?.name?.toLowerCase().includes(term) ||
        application.student?.enrollment_no?.toLowerCase().includes(term) ||
        application.job?.title?.toLowerCase().includes(term) ||
        application.company?.name?.toLowerCase().includes(term)
      );
    });
  }, [applications, statusFilter, debounced, isManager]);

  const counts = useMemo(() => {
    const base = Object.fromEntries(STATUSES.map((status) => [status, 0]));
    (applications || []).forEach((application) => {
      base[application.status] = (base[application.status] || 0) + 1;
    });
    return base;
  }, [applications]);

  const handleWithdraw = async () => {
    setWithdrawLoading(true);
    try {
      await api.delete(`/applications/${withdrawing.id}`);
      toast({ title: "Application withdrawn", message: "The recruiter will no longer see this application." });
      setWithdrawing(null);
      setSelected(null);
      refetch();
    } catch (err) {
      toast({ type: "error", title: "Could not withdraw", message: getErrorMessage(err) });
    } finally {
      setWithdrawLoading(false);
    }
  };

  const exportCsv = () => {
    if (!filtered.length) return;
    downloadCsv(
      "campushire_applications.csv",
      filtered.map((application) => ({
        Student: application.student?.name || user?.full_name,
        Enrollment: application.student?.enrollment_no || "",
        Department: application.student?.department || "",
        CGPA: application.student?.cgpa ?? "",
        Company: application.company?.name,
        Role: application.job?.title,
        Package: application.job?.package_lpa,
        Status: application.status,
        "Applied On": formatDate(application.applied_at),
      }))
    );
    toast({ title: "Applications exported", message: `${filtered.length} rows downloaded.` });
  };

  const tabs = [
    { value: "all", label: "All", count: applications?.length || 0 },
    ...STATUSES.map((status) => ({
      value: status,
      label: status,
      count: counts[status] || 0,
    })),
  ];

  return (
    <div className="space-y-5">
      <PageHeader
        eyebrow={isManager ? "Application management" : "My applications"}
        title={isManager ? "Candidate pipeline" : "Application tracker"}
        description={
          isManager
            ? "Move candidates through the recruitment funnel. Selecting a candidate publishes a placement result automatically."
            : "Follow every application from submission to offer, and withdraw early applications if your plans change."
        }
        actions={
          <Button variant="secondary" icon={Download} onClick={exportCsv} disabled={!filtered.length}>
            Export CSV
          </Button>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          label={isManager ? "Total applications" : "Applications sent"}
          value={applications?.length || 0}
          helper={isManager ? "Across all opportunities" : "This placement season"}
          icon={ClipboardList}
        />
        <StatCard
          label="In review"
          value={(counts["Applied"] || 0) + (counts["Under Review"] || 0)}
          helper="Awaiting recruiter action"
          icon={Search}
        />
        <StatCard
          label="Interview stage"
          value={(counts.Shortlisted || 0) + (counts.Interview || 0)}
          helper="Shortlisted or interviewing"
          icon={Video}
        />
        <StatCard
          label="Selected"
          value={counts.Selected || 0}
          helper="Offers confirmed"
          icon={UserCheck}
        />
      </div>

      <div className="flex flex-wrap items-center gap-2.5">
        {isManager && (
          <SearchInput
            value={search}
            onChange={setSearch}
            placeholder="Search candidates, roles or companies…"
            className="min-w-[260px] flex-1"
          />
        )}
        <div className={isManager ? "" : "w-full"}>
          <Tabs value={statusFilter} onChange={setStatusFilter} tabs={tabs} />
        </div>
      </div>

      <Card padded={false}>
        {loading ? (
          <TableSkeleton rows={7} cols={6} />
        ) : error ? (
          <ErrorState error={error} onRetry={refetch} />
        ) : filtered.length === 0 ? (
          <EmptyState
            icon={ClipboardList}
            title="No applications in this view"
            description={
              isManager
                ? "Applications will appear as students apply to your opportunities."
                : "Start with the job board and apply to roles you're eligible for."
            }
            action={
              <Link to="/jobs">
                <Button size="sm" variant="secondary">
                  Browse opportunities
                </Button>
              </Link>
            }
          />
        ) : (
          <TableWrap>
            <thead>
              <tr>
                {isManager && <Th>Candidate</Th>}
                <Th>Role & company</Th>
                <Th>Package</Th>
                <Th>Applied</Th>
                <Th>Status</Th>
                <Th className="text-right">Review</Th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filtered.map((application) => (
                <tr key={application.id} className="transition hover:bg-slate-50/70">
                  {isManager && (
                    <Td>
                      <div className="flex items-center gap-2.5">
                        <Avatar name={application.student?.name} size="xs" />
                        <div>
                          <p className="text-[12.5px] font-semibold text-slate-800">
                            {application.student?.name}
                          </p>
                          <p className="text-[11px] text-slate-500">
                            {application.student?.department} · CGPA{" "}
                            {Number(application.student?.cgpa ?? 0).toFixed(2)}
                          </p>
                        </div>
                      </div>
                    </Td>
                  )}
                  <Td>
                    <p className="text-[12.5px] font-medium text-slate-800">{application.job?.title}</p>
                    <p className="text-[11px] text-slate-500">{application.company?.name}</p>
                  </Td>
                  <Td>
                    <span className="text-[12px] font-medium text-slate-700">
                      {formatPackage(application.job?.package_lpa)}
                    </span>
                  </Td>
                  <Td className="text-[12px]">{formatDate(application.applied_at)}</Td>
                  <Td>
                    <div className="flex items-center gap-2">
                      <StatusBadge status={application.status} />
                      {application.status === "Selected" && (
                        <Badge tone="emerald">Offer</Badge>
                      )}
                    </div>
                  </Td>
                  <Td>
                    <div className="flex items-center justify-end">
                      <Button
                        size="sm"
                        variant="secondary"
                        icon={Eye}
                        onClick={() => setSelected(application)}
                      >
                        View
                      </Button>
                    </div>
                  </Td>
                </tr>
              ))}
            </tbody>
          </TableWrap>
        )}
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 px-5 py-3 text-[11px] text-slate-500">
          <span>{filtered.length} application{filtered.length === 1 ? "" : "s"} shown</span>
          <span>Updated in real time as recruiters progress candidates</span>
        </div>
      </Card>

      <ApplicationDetailModal
        application={selected}
        role={user?.role}
        open={Boolean(selected)}
        onClose={() => setSelected(null)}
        onUpdated={refetch}
        onWithdraw={(application) => {
          setSelected(null);
          setWithdrawing(application);
        }}
      />
      <ConfirmDialog
        open={Boolean(withdrawing)}
        onClose={() => setWithdrawing(null)}
        onConfirm={handleWithdraw}
        loading={withdrawLoading}
        title="Withdraw application?"
        description={
          withdrawing
            ? `Your application for ${withdrawing.job?.title} at ${withdrawing.company?.name} will be removed.`
            : undefined
        }
        confirmLabel="Withdraw application"
      />
    </div>
  );
}
