import { useEffect, useState } from "react";
import api, { getErrorMessage } from "../../lib/api";
import { useToast } from "../../context/ToastContext";
import { toInputDate } from "../../lib/format";
import { Button, Checkbox, Input, Modal, Select, Textarea } from "../ui";

const EMPTY = {
  student_id: "",
  job_id: "",
  role_title: "",
  package_lpa: "",
  location: "",
  offer_date: toInputDate(new Date()),
  notes: "",
  is_published: true,
};

export default function PlacementFormModal({ open, onClose, placement, onSaved }) {
  const { toast } = useToast();
  const [form, setForm] = useState(EMPTY);
  const [students, setStudents] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadingOptions, setLoadingOptions] = useState(false);
  const [error, setError] = useState("");
  const editing = Boolean(placement);

  useEffect(() => {
    if (!open) return;
    setError("");
    setForm(
      placement
        ? {
            student_id: String(placement.student_id ?? ""),
            job_id: String(placement.job_id ?? ""),
            role_title: placement.role_title || "",
            package_lpa: String(placement.package_lpa ?? ""),
            location: placement.location || "",
            offer_date: toInputDate(placement.offer_date),
            notes: placement.notes || "",
            is_published: Boolean(placement.is_published),
          }
        : EMPTY
    );
    if (placement) return;
    setLoadingOptions(true);
    Promise.all([
      api.get("/students", { params: { per_page: 200 } }),
      api.get("/jobs", { params: { per_page: 200 } }),
    ])
      .then(([studentResponse, jobResponse]) => {
        setStudents(studentResponse.data.data);
        setJobs(jobResponse.data.data);
      })
      .catch(() => {})
      .finally(() => setLoadingOptions(false));
  }, [open, placement]);

  const update = (field) => (event) =>
    setForm((current) => ({ ...current, [field]: event.target.value }));

  const selectJob = (event) => {
    const jobId = event.target.value;
    const job = jobs.find((item) => String(item.id) === jobId);
    setForm((current) => ({
      ...current,
      job_id: jobId,
      role_title: job?.title || current.role_title,
      package_lpa: job ? String(job.package_lpa) : current.package_lpa,
      location: job?.location || current.location,
    }));
  };

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = {
        role_title: form.role_title.trim(),
        package_lpa: Number(form.package_lpa),
        location: form.location || null,
        offer_date: form.offer_date || null,
        notes: form.notes || null,
        is_published: form.is_published,
      };
      if (editing) {
        await api.put(`/placements/${placement.id}`, payload);
        toast({ title: "Placement updated", message: "The offer record has been saved." });
      } else {
        await api.post("/placements", {
          ...payload,
          student_id: Number(form.student_id),
          job_id: form.job_id ? Number(form.job_id) : undefined,
        });
        toast({
          title: "Placement recorded",
          message: form.is_published
            ? "The result is now visible to the student."
            : "Saved as an unpublished draft.",
        });
      }
      onSaved?.();
      onClose();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={editing ? "Edit placement result" : "Record a placement"}
      description={
        editing
          ? "Update the offer details. Publishing makes the result visible to the student."
          : "Link a student to a job offer. Selecting a job pre-fills the role details."
      }
      size="lg"
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button onClick={submit} loading={loading}>
            {editing ? "Save changes" : "Record placement"}
          </Button>
        </>
      }
    >
      <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
        {error && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-[13px] font-medium text-rose-300 sm:col-span-2">
            {error}
          </div>
        )}

        {!editing && (
          <>
            <Select
              id="placement_student"
              label="Student"
              placeholder={loadingOptions ? "Loading students…" : "Select student"}
              options={students.map((student) => ({
                value: String(student.id),
                label: `${student.name} · ${student.enrollment_no}`,
              }))}
              value={form.student_id}
              onChange={update("student_id")}
              required
            />
            <Select
              id="placement_job"
              label="Job opportunity"
              placeholder={loadingOptions ? "Loading opportunities…" : "Select opportunity"}
              options={jobs.map((job) => ({
                value: String(job.id),
                label: `${job.title} · ${job.company?.name}`,
              }))}
              value={form.job_id}
              onChange={selectJob}
              required
            />
          </>
        )}

        <Input
          id="placement_role"
          label="Role title"
          value={form.role_title}
          onChange={update("role_title")}
          required
        />
        <Input
          id="placement_package"
          label="Package (LPA)"
          type="number"
          step="0.1"
          min="0"
          max="200"
          value={form.package_lpa}
          onChange={update("package_lpa")}
          required
        />
        <Input
          id="placement_location"
          label="Work location"
          value={form.location}
          onChange={update("location")}
        />
        <Input
          id="placement_date"
          label="Offer date"
          type="date"
          value={form.offer_date}
          onChange={update("offer_date")}
          required
        />
        <Textarea
          id="placement_notes"
          label="Internal notes"
          rows={2}
          placeholder="Joining date, offer letter reference, remarks…"
          value={form.notes}
          onChange={update("notes")}
          className="sm:col-span-2"
        />
        <Checkbox
          id="placement_published"
          label="Publish this result"
          description="Published results appear in the student's placement record and reports."
          checked={form.is_published}
          onChange={(event) =>
            setForm((current) => ({ ...current, is_published: event.target.checked }))
          }
          className="sm:col-span-2"
        />
      </form>
    </Modal>
  );
}
