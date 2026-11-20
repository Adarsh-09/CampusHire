import { useEffect, useMemo, useState } from "react";
import {
  Building2,
  Download,
  Eye,
  EyeOff,
  MapPin,
  Pencil,
  Plus,
  Trash2,
  TrendingUp,
  Trophy,
  Users,
} from "lucide-react";
import api, { getErrorMessage } from "../lib/api";
import useApi from "../lib/useApi";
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
  Select,
  StatCard,
  TableSkeleton,
  TableWrap,
  Td,
  Th,
} from "../components/ui";
import PlacementFormModal from "../components/placements/PlacementFormModal";

export default function Placements() {
  const { user } = useAuth();
  const { toast } = useToast();
  const isAdmin = user?.role === "admin";
  const [department, setDepartment] = useState("");
  const [companyId, setCompanyId] = useState("");
  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [options, setOptions] = useState({ departments: [], companies: [] });

  const { data: placements, loading, error, refetch } = useApi(
    () =>
      api.get("/placements", {
        params: {
          per_page: 200,
          department: department || undefined,
          company_id: companyId || undefined,
        },
      }),
    [department, companyId]
  );

  useEffect(() => {
    if (!isAdmin) return;
    Promise.all([
      api.get("/meta"),
      api.get("/companies", { params: { per_page: 100 } }),
    ])
      .then(([metaResponse, companyResponse]) =>
        setOptions({
          departments: metaResponse.data.data.departments,
          companies: companyResponse.data.data,
        })
      )
      .catch(() => {});
  }, [isAdmin]);

  const stats = useMemo(() => {
    const rows = placements || [];
    const packages = rows.map((row) => Number(row.package_lpa));
    const uniqueStudents = new Set(rows.map((row) => row.student_id));
    return {
      offers: rows.length,
      students: uniqueStudents.size,
      average: packages.length
        ? (packages.reduce((total, value) => total + value, 0) / packages.length).toFixed(2)
        : 0,
      highest: packages.length ? Math.max(...packages) : 0,
      published: rows.filter((row) => row.is_published).length,
    };
  }, [placements]);

  const exportCsv = () => {
    if (!placements?.length) return;
    downloadCsv(
      "campushire_placement_results.csv",
      placements.map((row) => ({
        Student: row.student?.name,
        Enrollment: row.student?.enrollment_no,
        Department: row.student?.department,
        Batch: row.student?.graduation_year,
        Company: row.company?.name,
        Role: row.role_title,
        Package: row.package_lpa,
        Location: row.location,
        "Offer Date": formatDate(row.offer_date),
        Published: row.is_published ? "Yes" : "No",
      }))
    );
    toast({ title: "Placement results exported", message: `${placements.length} rows downloaded.` });
  };

  const handleDelete = async () => {
    setDeleteLoading(true);
    try {
      await api.delete(`/placements/${deleting.id}`);
      toast({ title: "Placement deleted", message: "The offer record has been removed." });
      setDeleting(null);
      refetch();
    } catch (err) {
      toast({ type: "error", title: "Could not delete", message: getErrorMessage(err) });
    } finally {
      setDeleteLoading(false);
    }
  };

  const togglePublish = async (placement) => {
    try {
      await api.put(`/placements/${placement.id}`, { is_published: !placement.is_published });
      toast({
        title: placement.is_published ? "Result unpublished" : "Result published",
        message: placement.is_published
          ? "The result is now hidden from the student."
          : "The student can now see this placement result.",
      });
      refetch();
    } catch (err) {
      toast({ type: "error", title: "Could not update", message: getErrorMessage(err) });
    }
  };

  const studentView = user?.role === "student";

  if (studentView) {
    return <StudentPlacements placements={placements} loading={loading} error={error} refetch={refetch} />;
  }

  return (
    <div className="space-y-5">
      <PageHeader
        eyebrow="Placement results"
        title={isAdmin ? "Offer records" : "Your campus offers"}
        description={
          isAdmin
            ? "Maintain placement outcomes, publish results and keep offer analytics accurate."
            : "Placement results published by the placement cell for your hiring drives."
        }
        actions={
          isAdmin ? (
            <>
              <Button variant="secondary" icon={Download} onClick={exportCsv} disabled={!placements?.length}>
                Export CSV
              </Button>
              <Button
                icon={Plus}
                onClick={() => {
                  setEditing(null);
                  setFormOpen(true);
                }}
              >
                Record placement
              </Button>
            </>
          ) : null
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          label="Total offers"
          value={stats.offers}
          helper={`${stats.published} published results`}
          icon={Trophy}
        />
        <StatCard
          label="Students placed"
          value={stats.students}
          helper="Unique candidates with an offer"
          icon={Users}
        />
        <StatCard
          label="Average package"
          value={formatPackage(stats.average)}
          helper="Across recorded offers"
          icon={TrendingUp}
        />
        <StatCard
          label="Highest package"
          value={formatPackage(stats.highest)}
          helper="Top offer this season"
          icon={Building2}
        />
      </div>

      {isAdmin && (
        <div className="flex flex-wrap items-center gap-2.5">
          <Select
            options={options.departments}
            placeholder="All departments"
            value={department}
            onChange={(event) => setDepartment(event.target.value)}
            className="w-full sm:w-auto"
          />
          <Select
            options={options.companies.map((company) => ({
              value: String(company.id),
              label: company.name,
            }))}
            placeholder="All companies"
            value={companyId}
            onChange={(event) => setCompanyId(event.target.value)}
            className="w-full sm:w-auto"
          />
          {(department || companyId) && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                setDepartment("");
                setCompanyId("");
              }}
            >
              Clear filters
            </Button>
          )}
          <span className="ml-auto text-[11.5px] font-medium text-slate-500">
            {placements?.length || 0} record{placements?.length === 1 ? "" : "s"}
          </span>
        </div>
      )}

      <Card padded={false}>
        {loading ? (
          <TableSkeleton rows={6} cols={6} />
        ) : error ? (
          <ErrorState error={error} onRetry={refetch} />
        ) : placements?.length === 0 ? (
          <EmptyState
            icon={Trophy}
            title="No placement results yet"
            description={
              isAdmin
                ? "Record an offer manually, or mark an application as Selected to publish one automatically."
                : "Published results for your company will appear here after the placement cell records them."
            }
            action={
              isAdmin ? (
                <Button
                  size="sm"
                  icon={Plus}
                  onClick={() => {
                    setEditing(null);
                    setFormOpen(true);
                  }}
                >
                  Record placement
                </Button>
              ) : null
            }
          />
        ) : (
          <TableWrap>
            <thead>
              <tr>
                <Th>Student</Th>
                <Th>Company & role</Th>
                <Th>Package</Th>
                <Th>Location</Th>
                <Th>Offer date</Th>
                <Th>Visibility</Th>
                {isAdmin && <Th className="text-right">Actions</Th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {placements.map((placement) => (
                <tr key={placement.id} className="transition hover:bg-slate-50/70">
                  <Td>
                    <div className="flex items-center gap-2.5">
                      <Avatar name={placement.student?.name} size="xs" />
                      <div>
                        <p className="text-[12.5px] font-semibold text-slate-800">
                          {placement.student?.name}
                        </p>
                        <p className="text-[11px] text-slate-500">
                          {placement.student?.department} · {placement.student?.graduation_year}
                        </p>
                      </div>
                    </div>
                  </Td>
                  <Td>
                    <p className="text-[12.5px] font-medium text-slate-800">{placement.role_title}</p>
                    <p className="text-[11px] text-slate-500">{placement.company?.name}</p>
                  </Td>
                  <Td className="font-semibold text-slate-800">
                    {formatPackage(placement.package_lpa)}
                  </Td>
                  <Td>
                    <span className="inline-flex items-center gap-1 text-[12px]">
                      <MapPin size={12} className="text-slate-400" />
                      {placement.location || "—"}
                    </span>
                  </Td>
                  <Td className="text-[12px]">{formatDate(placement.offer_date)}</Td>
                  <Td>
                    <Badge tone={placement.is_published ? "emerald" : "amber"} dot>
                      {placement.is_published ? "Published" : "Draft"}
                    </Badge>
                  </Td>
                  {isAdmin && (
                    <Td>
                      <div className="flex items-center justify-end gap-1">
                        <button
                          onClick={() => togglePublish(placement)}
                          className="rounded-lg p-1.5 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
                          title={placement.is_published ? "Unpublish result" : "Publish result"}
                        >
                          {placement.is_published ? <EyeOff size={15} /> : <Eye size={15} />}
                        </button>
                        <button
                          onClick={() => {
                            setEditing(placement);
                            setFormOpen(true);
                          }}
                          className="rounded-lg p-1.5 text-slate-400 transition hover:bg-sky-500/10 hover:text-sky-300"
                          title="Edit placement"
                        >
                          <Pencil size={15} />
                        </button>
                        <button
                          onClick={() => setDeleting(placement)}
                          className="rounded-lg p-1.5 text-slate-400 transition hover:bg-rose-500/10 hover:text-rose-300"
                          title="Delete placement"
                        >
                          <Trash2 size={15} />
                        </button>
                      </div>
                    </Td>
                  )}
                </tr>
              ))}
            </tbody>
          </TableWrap>
        )}
      </Card>

      <PlacementFormModal
        open={formOpen}
        onClose={() => {
          setFormOpen(false);
          setEditing(null);
        }}
        placement={editing}
        onSaved={refetch}
      />
      <ConfirmDialog
        open={Boolean(deleting)}
        onClose={() => setDeleting(null)}
        onConfirm={handleDelete}
        loading={deleteLoading}
        title="Delete placement record?"
        description={
          deleting
            ? `This removes ${deleting.student?.name}'s offer at ${deleting.company?.name} from all reports.`
            : undefined
        }
        confirmLabel="Delete placement"
      />
    </div>
  );
}

function StudentPlacements({ placements, loading, error, refetch }) {
  const { user } = useAuth();
  const mine = (placements || []).filter(
    (placement) => placement.student?.email === user?.email
  );
  const offers = mine.length ? mine : placements || [];

  if (loading) return <TableSkeleton rows={4} cols={4} />;
  if (error) return <ErrorState error={error} onRetry={refetch} />;

  return (
    <div className="space-y-5">
      <PageHeader
        eyebrow="Placement results"
        title="Offer outcomes"
        description="Every placement published by the placement cell this season, including your own confirmed offers."
      />

      {offers.length === 0 ? (
        <Card>
          <EmptyState
            icon={Trophy}
            title="No published results yet"
            description="When offers are confirmed by recruiters, they will be published here."
          />
        </Card>
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          {offers.map((placement) => {
            const isMine = placement.student?.email === user?.email;
            return (
              <Card key={placement.id} className="relative overflow-hidden" padded={false}>
                {isMine && (
                  <span className="absolute right-4 top-4 rounded-md border border-emerald-500/25 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
                    Your offer
                  </span>
                )}
                <div className="border-b border-slate-100 p-5">
                  <div className="flex items-start gap-3">
                    <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-50 text-navy-700">
                      <Building2 size={20} />
                    </span>
                    <div className="min-w-0">
                      <p className="text-[11px] font-semibold text-brand-600">
                        {placement.company?.name}
                      </p>
                      <h3 className="mt-0.5 font-display text-base font-bold text-slate-900">
                        {placement.role_title}
                      </h3>
                      <p className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11.5px] text-slate-500">
                        <span className="inline-flex items-center gap-1">
                          <MapPin size={11} /> {placement.location || "Location not specified"}
                        </span>
                        <span>Offer {formatDate(placement.offer_date)}</span>
                      </p>
                    </div>
                  </div>
                  <div className="mt-4 flex items-end justify-between gap-3 rounded-xl bg-slate-50 px-4 py-3">
                    <div>
                      <p className="text-[10px] font-semibold text-slate-400">
                        Annual package
                      </p>
                      <p className="mt-0.5 font-display text-xl font-bold text-slate-900">
                        {formatPackage(placement.package_lpa)}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-[10px] font-semibold text-slate-400">
                        Candidate
                      </p>
                      <p className="mt-0.5 text-[12px] font-semibold text-slate-700">
                        {placement.student?.name}
                      </p>
                      <p className="text-[10.5px] text-slate-500">
                        {placement.student?.department}
                      </p>
                    </div>
                  </div>
                </div>
                {placement.notes && !isMine && (
                  <p className="px-5 py-3 text-[11.5px] text-slate-500">{placement.notes}</p>
                )}
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
