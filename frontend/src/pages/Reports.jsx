import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  Building2,
  Download,
  IndianRupee,
  Percent,
  Trophy,
  Users,
} from "lucide-react";
import api from "../lib/api";
import useApi from "../lib/useApi";
import { useToast } from "../context/ToastContext";
import { downloadCsv } from "../lib/download";
import { formatDate, formatPackage } from "../lib/format";
import {
  Badge,
  Button,
  Card,
  CardHeader,
  EmptyState,
  ErrorState,
  LoadingBlock,
  PageHeader,
  StatCard,
  TableWrap,
  Td,
  Th,
} from "../components/ui";
import { CHART_COLORS, tooltipStyle } from "../components/charts/ChartTheme";

const BAND_COLORS = {
  "20+ LPA": "#e89c2c",
  "12–20 LPA": "#8f8f9c",
  "6–12 LPA": "#6a6a78",
  "Below 6 LPA": "#4b4b57",
};

export default function Reports() {
  const { toast } = useToast();
  const { data, loading, error, refetch } = useApi(() => api.get("/analytics/reports"));

  if (loading) return <LoadingBlock label="Compiling placement report…" />;
  if (error) return <ErrorState error={error} onRetry={refetch} />;

  const { summary, package_bands: bands, departments, companies, placements } = data;

  const exportCsv = () => {
    if (!placements?.length) return;
    downloadCsv(
      "campushire_placement_report.csv",
      placements.map((placement) => ({
        Student: placement.student?.name,
        Enrollment: placement.student?.enrollment_no,
        Department: placement.student?.department,
        Batch: placement.student?.graduation_year,
        Company: placement.company?.name,
        Role: placement.role_title,
        Package: placement.package_lpa,
        Location: placement.location,
        "Offer Date": placement.offer_date,
      }))
    );
    toast({ title: "Report exported", message: `${placements.length} placements downloaded.` });
  };

  return (
    <div className="space-y-5">
      <PageHeader
        eyebrow="Reports & analytics"
        title="Placement performance report"
        description="Season-wide offer outcomes, package distribution and department coverage for the placement committee."
        actions={
          <Button variant="secondary" icon={Download} onClick={exportCsv} disabled={!placements?.length}>
            Export report
          </Button>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          label="Total offers"
          value={summary.total_offers}
          helper={`${summary.students_placed} students placed`}
          icon={Trophy}
        />
        <StatCard
          label="Average package"
          value={formatPackage(summary.average_package)}
          helper="Across every published offer"
          icon={IndianRupee}
        />
        <StatCard
          label="Highest package"
          value={formatPackage(summary.highest_package)}
          helper={`Median ${formatPackage(summary.median_package)}`}
          icon={Building2}
        />
        <StatCard
          label="Recruiting companies"
          value={companies.length}
          helper="Companies with at least one offer"
          icon={Users}
        />
      </div>

      {placements.length === 0 ? (
        <Card>
          <EmptyState
            icon={Trophy}
            title="No placement data available"
            description="Publish placement results to unlock package distribution and department analytics."
          />
        </Card>
      ) : (
        <>
          <div className="grid gap-5 xl:grid-cols-12">
            <Card className="xl:col-span-7" padded={false}>
              <div className="px-5 pt-5">
                <CardHeader
                  title="Package distribution"
                  description="Offer count by annual compensation band"
                />
              </div>
              <div className="h-[300px] px-2 pb-4 pt-6">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={bands} margin={{ top: 8, right: 20, left: 0, bottom: 4 }}>
                    <CartesianGrid strokeDasharray="4 4" stroke="rgba(255,255,255,0.08)" vertical={false} />
                    <XAxis
                      dataKey="band"
                      tickLine={false}
                      axisLine={false}
                      tick={{ fontSize: 11, fill: "#94a3b8" }}
                      dy={6}
                    />
                    <YAxis
                      allowDecimals={false}
                      tickLine={false}
                      axisLine={false}
                      tick={{ fontSize: 11, fill: "#94a3b8" }}
                      width={28}
                    />
                    <Tooltip {...tooltipStyle} cursor={{ fill: "rgba(255,255,255,0.04)" }} />
                    <Bar dataKey="count" name="Offers" radius={[8, 8, 0, 0]} maxBarSize={64}>
                      {bands.map((entry) => (
                        <Cell
                          key={entry.band}
                          fill={BAND_COLORS[entry.band] || CHART_COLORS.blue}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="xl:col-span-5">
              <CardHeader
                title="Department coverage"
                description="Placement rate against the total student cohort"
              />
              <div className="mt-5 space-y-4">
                {departments.map((department) => (
                  <div key={department.department}>
                    <div className="mb-1.5 flex items-center justify-between gap-3">
                      <span className="truncate text-[12.5px] font-medium text-slate-700">
                        {department.department}
                      </span>
                      <span className="shrink-0 text-[11.5px] text-slate-500">
                        <strong className="text-slate-800">{department.placed}</strong> /{" "}
                        {department.eligible_students}
                        <span className="ml-1.5 font-semibold text-brand-600">
                          {department.rate}%
                        </span>
                      </span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded bg-white/10">
                      <div
                        className="h-full rounded bg-brand-500 transition-[width] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)]"
                        style={{ width: `${Math.min(100, department.rate)}%` }}
                      />
                    </div>
                    <p className="mt-1 text-[10.5px] text-slate-400">
                      Average package {formatPackage(department.avg_package)}
                    </p>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          <div className="grid gap-5 xl:grid-cols-12">
            <Card className="xl:col-span-6" padded={false}>
              <div className="px-5 pt-5">
                <CardHeader
                  title="Recruiter contribution"
                  description="Offers and packages by company"
                />
              </div>
              <div className="mt-4">
                <TableWrap>
                  <thead>
                    <tr>
                      <Th>Company</Th>
                      <Th>Offers</Th>
                      <Th>Average</Th>
                      <Th>Top offer</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {companies.map((company) => (
                      <tr key={company.company} className="transition hover:bg-slate-50/70">
                        <Td className="text-[12.5px] font-medium text-slate-800">
                          {company.company}
                        </Td>
                        <Td>
                          <Badge tone="brand">{company.offers}</Badge>
                        </Td>
                        <Td className="text-[12px]">{formatPackage(company.avg_package)}</Td>
                        <Td className="text-[12px] font-semibold text-slate-800">
                          {formatPackage(company.top_package)}
                        </Td>
                      </tr>
                    ))}
                  </tbody>
                </TableWrap>
              </div>
            </Card>

            <Card className="xl:col-span-6" padded={false}>
              <div className="flex items-center justify-between px-5 pt-5">
                <CardHeader
                  title="Placement summary"
                  description="Department-wise averages"
                />
                <span className="inline-flex items-center gap-1 text-[11.5px] font-medium text-slate-500">
                  <Percent size={13} /> Rates
                </span>
              </div>
              <div className="mt-4">
                <TableWrap>
                  <thead>
                    <tr>
                      <Th>Department</Th>
                      <Th>Cohort</Th>
                      <Th>Placed</Th>
                      <Th>Rate</Th>
                      <Th>Avg. package</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {departments.map((department) => (
                      <tr key={department.department} className="transition hover:bg-slate-50/70">
                        <Td className="max-w-[190px] truncate text-[12.5px] font-medium text-slate-800">
                          {department.department}
                        </Td>
                        <Td className="text-[12px]">{department.eligible_students}</Td>
                        <Td className="text-[12px]">{department.placed}</Td>
                        <Td>
                          <Badge
                            tone={
                              department.rate >= 60
                                ? "emerald"
                                : department.rate >= 30
                                ? "amber"
                                : "rose"
                            }
                          >
                            {department.rate}%
                          </Badge>
                        </Td>
                        <Td className="text-[12px]">{formatPackage(department.avg_package)}</Td>
                      </tr>
                    ))}
                  </tbody>
                </TableWrap>
              </div>
            </Card>
          </div>

          <Card padded={false}>
            <div className="flex flex-wrap items-center justify-between gap-3 px-5 pt-5">
              <CardHeader
                title="Published placement records"
                description="Every offer included in this report"
              />
              <span className="text-[11.5px] font-medium text-slate-500">
                {placements.length} records
              </span>
            </div>
            <div className="mt-4 max-h-[460px] overflow-y-auto">
              <TableWrap>
                <thead className="sticky top-0 z-10">
                  <tr>
                    <Th>Student</Th>
                    <Th>Department</Th>
                    <Th>Company</Th>
                    <Th>Role</Th>
                    <Th>Package</Th>
                    <Th>Offer date</Th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {placements.map((placement) => (
                    <tr key={placement.id} className="transition hover:bg-slate-50/70">
                      <Td>
                        <p className="text-[12.5px] font-semibold text-slate-800">
                          {placement.student?.name}
                        </p>
                        <p className="text-[10.5px] text-slate-500">
                          {placement.student?.enrollment_no}
                        </p>
                      </Td>
                      <Td className="text-[12px]">{placement.student?.department}</Td>
                      <Td className="text-[12px]">{placement.company?.name}</Td>
                      <Td className="text-[12px]">{placement.role_title}</Td>
                      <Td className="text-[12px] font-semibold text-slate-800">
                        {formatPackage(placement.package_lpa)}
                      </Td>
                      <Td className="text-[12px]">{formatDate(placement.offer_date)}</Td>
                    </tr>
                  ))}
                </tbody>
              </TableWrap>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}
