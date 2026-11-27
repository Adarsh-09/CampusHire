import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  BriefcaseBusiness,
  Building2,
  CalendarClock,
  CheckCircle2,
  IndianRupee,
  MapPin,
  ShieldCheck,
  Users,
  XCircle,
} from "lucide-react";
import api, { getErrorMessage } from "../../lib/api";
import { useToast } from "../../context/ToastContext";
import { formatDate, formatPackage, relativeDeadline } from "../../lib/format";
import {
  Badge,
  Button,
  EligibilityBadge,
  EmptyState,
  JobStatusBadge,
  LoadingBlock,
  Modal,
  StatusBadge,
  Textarea,
} from "../ui";

export default function JobDetailsModal({ jobId, onClose, role, onChanged }) {
  const { toast } = useToast();
  const navigate = useNavigate();
  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [applying, setApplying] = useState(false);
  const [coverNote, setCoverNote] = useState("");
  const [showNote, setShowNote] = useState(false);

  useEffect(() => {
    if (!jobId) return;
    let active = true;
    setLoading(true);
    setError(null);
    setCoverNote("");
    setShowNote(false);
    api
      .get(`/jobs/${jobId}`)
      .then((response) => active && setJob(response.data.data))
      .catch((err) => active && setError(err))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [jobId]);

  const apply = async () => {
    setApplying(true);
    try {
      await api.post("/applications", { job_id: job.id, cover_note: coverNote || undefined });
      toast({
        title: "Application submitted",
        message: `Your application for ${job.title} is now with ${job.company?.name}.`,
      });
      setShowNote(false);
      onChanged?.();
      onClose();
    } catch (err) {
      toast({ type: "error", title: "Could not apply", message: getErrorMessage(err) });
    } finally {
      setApplying(false);
    }
  };

  const open = Boolean(jobId);
  const eligibility = job?.eligibility;
  const studentEligibility = job?.eligibility_result;
  const applied = job?.my_application;
  const canApply =
    role === "student" &&
    studentEligibility?.eligible &&
    job?.is_open &&
    !applied;

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={job ? job.title : "Opportunity"}
      description={job ? `${job.company?.name} · ${job.location}` : "Loading role details…"}
      size="lg"
      footer={
        job ? (
          <div className="flex w-full flex-wrap items-center justify-between gap-2">
            <span className="text-[11.5px] text-slate-500">
              <CalendarClock size={13} className="-mt-0.5 mr-1 inline" />
              {relativeDeadline(job.deadline)} · Apply by {formatDate(job.deadline)}
            </span>
            <div className="flex flex-wrap items-center gap-2">
              <Button variant="secondary" onClick={onClose}>
                Close
              </Button>
              {role === "student" && !applied && (
                <Button
                  onClick={() => setShowNote((value) => !value)}
                  disabled={!canApply}
                  loading={applying && !showNote}
                >
                  {studentEligibility?.eligible
                    ? "Apply now"
                    : "Not eligible"}
                </Button>
              )}
              {role === "student" && applied && (
                <div className="flex items-center gap-2">
                  <span className="text-[12px] text-slate-500">Applied</span>
                  <StatusBadge status={applied.status} />
                </div>
              )}
              {(role === "admin" || role === "company") && (
                <Button
                  icon={ShieldCheck}
                  onClick={() => {
                    onClose();
                    navigate(`/eligibility?job=${job.id}`);
                  }}
                >
                  Review eligibility
                </Button>
              )}
            </div>
          </div>
        ) : null
      }
    >
      {loading ? (
        <LoadingBlock label="Loading opportunity…" />
      ) : error ? (
        <EmptyState title="Could not load role" description={error.message} />
      ) : job ? (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone="brand">{job.job_type}</Badge>
            <Badge tone="sky">{job.work_mode}</Badge>
            <JobStatusBadge status={job.status} />
            {studentEligibility && role === "student" && (
              <EligibilityBadge eligible={studentEligibility.eligible} />
            )}
          </div>

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              { icon: IndianRupee, label: "Package", value: formatPackage(job.package_lpa) },
              { icon: MapPin, label: "Location", value: job.location },
              { icon: Users, label: "Openings", value: job.openings },
              { icon: CalendarClock, label: "Deadline", value: formatDate(job.deadline) },
            ].map((item) => (
              <div key={item.label} className="rounded-xl border border-slate-200 bg-slate-50/60 p-3">
                <item.icon size={14} className="text-brand-600" />
                <p className="mt-1.5 text-[10px] font-semibold text-slate-400">
                  {item.label}
                </p>
                <p className="mt-0.5 truncate text-[12.5px] font-semibold text-slate-800">
                  {item.value}
                </p>
              </div>
            ))}
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-slate-200 p-3.5">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-navy-50 text-navy-700">
              <Building2 size={18} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-semibold text-slate-900">{job.company?.name}</p>
              <p className="text-[11.5px] text-slate-500">
                {job.company?.industry} · {job.company?.location || job.location}
              </p>
            </div>
            {job.company?.website && (
              <a
                href={job.company.website}
                target="_blank"
                rel="noreferrer"
                className="text-[12px] font-semibold text-brand-600 hover:text-brand-700"
              >
                Website
              </a>
            )}
          </div>

          <div>
            <h3 className="text-[11px] font-bold text-slate-500">
              About the role
            </h3>
            <p className="mt-1.5 text-[13px] leading-relaxed text-slate-600">{job.description}</p>
            {job.responsibilities?.length > 0 && (
              <ul className="mt-3 space-y-1.5">
                {job.responsibilities.map((item) => (
                  <li key={item} className="flex items-start gap-2 text-[12.5px] text-slate-600">
                    <BriefcaseBusiness size={13} className="mt-0.5 shrink-0 text-brand-500" />
                    {item}
                  </li>
                ))}
              </ul>
            )}
          </div>

          {eligibility && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
              <h3 className="flex items-center gap-1.5 text-[12px] font-bold text-slate-800">
                <ShieldCheck size={14} className="text-brand-600" /> Eligibility criteria
              </h3>
              <div className="mt-2.5 grid gap-2 text-[12px] sm:grid-cols-2">
                <p className="text-slate-600">
                  Minimum CGPA:{" "}
                  <span className="font-semibold text-slate-900">{eligibility.min_cgpa.toFixed(2)}</span>
                </p>
                <p className="text-slate-600">
                  Max backlogs:{" "}
                  <span className="font-semibold text-slate-900">{eligibility.max_backlogs}</span>
                </p>
                <p className="text-slate-600">
                  Graduation year:{" "}
                  <span className="font-semibold text-slate-900">
                    {eligibility.graduation_year || "Any"}
                  </span>
                </p>
                <p className="text-slate-600 sm:col-span-2">
                  Eligible branches:{" "}
                  <span className="font-semibold text-slate-900">
                    {eligibility.allowed_branches?.length
                      ? eligibility.allowed_branches.join(", ")
                      : "All branches"}
                  </span>
                </p>
                {eligibility.requires_resume && (
                  <p className="text-slate-600">Resume upload required</p>
                )}
              </div>
              {eligibility.additional_requirements && (
                <p className="mt-2.5 border-t border-slate-200 pt-2.5 text-[12px] leading-relaxed text-slate-500">
                  {eligibility.additional_requirements}
                </p>
              )}
            </div>
          )}

          {role === "student" && studentEligibility && (
            <div
              className={`rounded-xl border p-4 ${
                studentEligibility.eligible
                  ? "border-emerald-500/30 bg-emerald-500/10"
                  : "border-rose-500/30 bg-rose-500/10"
              }`}
            >
              <h3
                className={`flex items-center gap-1.5 text-[12px] font-bold ${
                  studentEligibility.eligible ? "text-emerald-300" : "text-rose-300"
                }`}
              >
                {studentEligibility.eligible ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
                {studentEligibility.eligible
                  ? "You meet every eligibility requirement"
                  : "You are not eligible for this role"}
              </h3>
              {studentEligibility.reasons?.length > 0 && (
                <ul className="mt-2 space-y-1">
                  {studentEligibility.reasons.map((reason) => (
                    <li key={reason} className="flex items-start gap-1.5 text-[12px] text-rose-300">
                      <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-rose-500" />
                      {reason}
                    </li>
                  ))}
                </ul>
              )}
              {studentEligibility.checks?.length > 0 && (
                <div className="mt-3 grid gap-1.5 border-t border-black/5 pt-2.5 sm:grid-cols-2">
                  {studentEligibility.checks.map((check) => (
                    <p key={check.key} className="flex items-center gap-1.5 text-[11.5px] text-slate-600">
                      {check.passed ? (
                        <CheckCircle2 size={12} className="text-emerald-500" />
                      ) : (
                        <XCircle size={12} className="text-rose-500" />
                      )}
                      {check.label}
                    </p>
                  ))}
                </div>
              )}
            </div>
          )}

          {showNote && role === "student" && (
            <div className="rounded-xl border border-brand-500/30 bg-brand-500/10 p-4">
              <Textarea
                id="cover_note"
                label="Why are you a good fit? (optional)"
                rows={3}
                maxLength={1000}
                placeholder="Share a short note with the recruiter…"
                value={coverNote}
                onChange={(event) => setCoverNote(event.target.value)}
              />
              <div className="mt-3 flex justify-end gap-2">
                <Button variant="secondary" size="sm" onClick={() => setShowNote(false)}>
                  Cancel
                </Button>
                <Button size="sm" onClick={apply} loading={applying}>
                  Submit application
                </Button>
              </div>
            </div>
          )}
        </div>
      ) : null}
    </Modal>
  );
}
