import { useEffect, useRef, useState } from "react";
import {
  BadgeCheck,
  CheckCircle2,
  Download,
  FileText,
  GraduationCap,
  KeyRound,
  Linkedin,
  Mail,
  Phone,
  Save,
  UploadCloud,
  UserRound,
} from "lucide-react";
import api, { getErrorMessage } from "../lib/api";
import useApi from "../lib/useApi";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { downloadFile } from "../lib/download";
import { formatDate } from "../lib/format";
import {
  Avatar,
  Badge,
  Button,
  Card,
  CardHeader,
  ErrorState,
  Input,
  LoadingBlock,
  ProgressBar,
  Select,
  Textarea,
} from "../components/ui";

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const isStudent = user?.role === "student";
  const { data: student, loading, error, refetch } = useApi(
    () => api.get("/students/me").then((response) => ({ data: response.data.data })),
    [],
    { skip: !isStudent }
  );

  if (isStudent && loading) return <LoadingBlock label="Loading your profile…" />;
  if (isStudent && error) return <ErrorState error={error} onRetry={refetch} />;

  return (
    <div className="space-y-5">
      <ProfileHero user={user} student={student} />
      {isStudent && student ? (
        <div className="grid gap-5 xl:grid-cols-12">
          <div className="xl:col-span-8">
            <StudentProfileForm student={student} onSaved={refetch} onRefreshUser={refreshUser} />
          </div>
          <div className="space-y-5 xl:col-span-4">
            <ResumeCard student={student} onUploaded={refetch} />
            <SecurityCard />
          </div>
        </div>
      ) : (
        <div className="grid gap-5 xl:grid-cols-12">
          <div className="xl:col-span-8">
            <AccountForm user={user} onRefreshUser={refreshUser} />
          </div>
          <div className="xl:col-span-4">
            <SecurityCard />
          </div>
        </div>
      )}
    </div>
  );
}

function ProfileHero({ user, student }) {
  const isStudent = user?.role === "student";
  const meta = {
    admin: { label: "Placement Officer", tone: "brand" },
    student: { label: "Student", tone: "emerald" },
    company: { label: "Recruiter", tone: "violet" },
  }[user?.role] || { label: "Member", tone: "neutral" };

  return (
    <Card className="relative overflow-hidden p-6">
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-brand-500/40 to-transparent" />
      <div className="flex flex-wrap items-center gap-4">
        <Avatar name={user?.full_name} size="lg" square />
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="font-display text-xl font-bold text-white">{user?.full_name}</h1>
            <Badge tone={meta.tone} dot>
              {meta.label}
            </Badge>
          </div>
          <div className="mt-1.5 flex flex-wrap items-center gap-x-4 gap-y-1 text-[12.5px] text-slate-400">
            <span className="inline-flex items-center gap-1.5">
              <Mail size={13} className="text-slate-500" /> {user?.email}
            </span>
            {user?.phone && (
              <span className="inline-flex items-center gap-1.5">
                <Phone size={13} className="text-slate-500" /> {user.phone}
              </span>
            )}
            {isStudent && student && (
              <span className="inline-flex items-center gap-1.5">
                <GraduationCap size={13} className="text-slate-500" /> {student.enrollment_no} · {student.department}
              </span>
            )}
          </div>
        </div>
        {isStudent && student && (
          <div className="w-full max-w-[190px]">
            <ProgressBar
              value={student.profile_completion}
              label="Profile strength"
              tone="bg-emerald-500"
            />
          </div>
        )}
      </div>
    </Card>
  );
}

function StudentProfileForm({ student, onSaved, onRefreshUser }) {
  const { toast } = useToast();
  const [meta, setMeta] = useState({ departments: [], years: [] });
  const [form, setForm] = useState(toForm(student));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => setForm(toForm(student)), [student]);

  useEffect(() => {
    api
      .get("/meta")
      .then((response) =>
        setMeta({
          departments: response.data.data.departments,
          years: response.data.data.graduation_years,
        })
      )
      .catch(() => {});
  }, []);

  const update = (field) => (event) =>
    setForm((current) => ({ ...current, [field]: event.target.value }));

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setSaving(true);
    try {
      await api.put("/students/me", {
        full_name: form.full_name.trim(),
        phone: form.phone || null,
        enrollment_no: form.enrollment_no.trim(),
        department: form.department,
        cgpa: Number(form.cgpa),
        backlogs: Number(form.backlogs || 0),
        graduation_year: Number(form.graduation_year),
        skills: form.skills.split(",").map((skill) => skill.trim()).filter(Boolean),
        bio: form.bio || null,
        linkedin_url: form.linkedin_url || null,
      });
      toast({
        title: "Profile updated",
        message: "Your academic profile is now used for live eligibility checks.",
      });
      onSaved?.();
      onRefreshUser?.();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card>
      <CardHeader
        title="Academic & personal details"
        description="Keep this accurate — recruiters and the eligibility engine rely on it."
      />
      <form onSubmit={submit} className="mt-5 space-y-5">
        {error && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-[13px] font-medium text-rose-300">
            {error}
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
          <Input
            id="profile_name"
            label="Full name"
            icon={UserRound}
            value={form.full_name}
            onChange={update("full_name")}
            required
          />
          <Input
            id="profile_email"
            label="College email"
            icon={Mail}
            value={student.email}
            disabled
            hint="Contact the placement cell to change your login email."
          />
          <Input
            id="profile_phone"
            label="Phone number"
            icon={Phone}
            placeholder="+91 98765 43210"
            value={form.phone}
            onChange={update("phone")}
          />
          <Input
            id="profile_enrollment"
            label="Enrollment number"
            value={form.enrollment_no}
            onChange={update("enrollment_no")}
            required
          />
          <Select
            id="profile_department"
            label="Department"
            options={meta.departments}
            value={form.department}
            onChange={update("department")}
            required
          />
          <Select
            id="profile_year"
            label="Graduation year"
            options={(meta.years.length ? meta.years : [2026]).map((year) => ({
              value: String(year),
              label: `Batch of ${year}`,
            }))}
            value={form.graduation_year}
            onChange={update("graduation_year")}
            required
          />
          <Input
            id="profile_cgpa"
            label="CGPA"
            type="number"
            step="0.01"
            min="0"
            max="10"
            value={form.cgpa}
            onChange={update("cgpa")}
            required
          />
          <Input
            id="profile_backlogs"
            label="Active backlogs"
            type="number"
            min="0"
            max="50"
            value={form.backlogs}
            onChange={update("backlogs")}
            required
          />
          <Input
            id="profile_skills"
            label="Skills"
            placeholder="Python, React, SQL"
            hint="Separate skills with commas."
            value={form.skills}
            onChange={update("skills")}
            className="sm:col-span-2"
          />
          <Input
            id="profile_linkedin"
            label="LinkedIn profile"
            icon={Linkedin}
            placeholder="https://linkedin.com/in/your-name"
            value={form.linkedin_url}
            onChange={update("linkedin_url")}
            className="sm:col-span-2"
          />
          <Textarea
            id="profile_bio"
            label="Short bio"
            rows={4}
            maxLength={500}
            placeholder="Summarise your strengths, projects and career interests."
            value={form.bio}
            onChange={update("bio")}
            className="sm:col-span-2"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
          <p className="text-[11.5px] text-slate-500">
            Changes are evaluated immediately against every open opportunity.
          </p>
          <Button type="submit" icon={Save} loading={saving}>
            Save profile
          </Button>
        </div>
      </form>
    </Card>
  );
}

function ResumeCard({ student, onUploaded }) {
  const { toast } = useToast();
  const inputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [downloading, setDownloading] = useState(false);

  const handleUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (file.size > 5 * 1024 * 1024) {
      toast({ type: "error", title: "File too large", message: "Resume must be 5 MB or smaller." });
      return;
    }
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("resume", file);
      await api.post("/students/me/resume", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      toast({ title: "Resume uploaded", message: `${file.name} is now visible to recruiters.` });
      onUploaded?.();
    } catch (err) {
      toast({ type: "error", title: "Upload failed", message: getErrorMessage(err) });
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  const handleDownload = async () => {
    setDownloading(true);
    try {
      await downloadFile(
        `/students/${student.id}/resume`,
        student.resume_filename || "resume.pdf"
      );
    } catch (err) {
      toast({ type: "error", title: "Download failed", message: getErrorMessage(err) });
    } finally {
      setDownloading(false);
    }
  };

  return (
    <Card>
      <CardHeader title="Resume" description="PDF, DOC or DOCX up to 5 MB" />
      {student.has_resume ? (
        <div className="mt-4 rounded-xl border border-slate-200 p-3.5">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-rose-500/15 text-rose-300">
              <FileText size={17} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="truncate text-[12.5px] font-semibold text-slate-800">
                {student.resume_filename}
              </p>
              <p className="text-[10.5px] text-slate-500">
                Uploaded {formatDate(student.resume_uploaded_at)}
              </p>
            </div>
          </div>
          <div className="mt-3 flex gap-2">
            <Button
              variant="secondary"
              size="sm"
              icon={Download}
              loading={downloading}
              onClick={handleDownload}
              className="flex-1"
            >
              Download
            </Button>
            <Button
              variant="secondary"
              size="sm"
              icon={UploadCloud}
              loading={uploading}
              onClick={() => inputRef.current?.click()}
              className="flex-1"
            >
              Replace
            </Button>
          </div>
        </div>
      ) : (
        <button
          onClick={() => inputRef.current?.click()}
          disabled={uploading}
          className="mt-4 flex w-full flex-col items-center gap-2 rounded-xl border-2 border-dashed border-white/10 bg-[#0b0d14] px-4 py-8 text-center transition hover:border-brand-500/40 hover:bg-brand-500/10"
        >
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-100 text-brand-600 shadow-sm">
            <UploadCloud size={20} />
          </span>
          <span className="text-[12.5px] font-semibold text-slate-800">
            {uploading ? "Uploading…" : "Upload your resume"}
          </span>
          <span className="text-[11px] leading-snug text-slate-500">
            Required for roles that mandate a resume.
          </span>
        </button>
      )}
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.doc,.docx"
        className="hidden"
        onChange={handleUpload}
      />
      <div className="mt-3 space-y-1.5">
        {[
          "One-page resume recommended",
          "Include projects, internships and skills",
          "Recruiters see the file when you apply",
        ].map((tip) => (
          <p key={tip} className="flex items-center gap-1.5 text-[11px] text-slate-500">
            <CheckCircle2 size={12} className="text-emerald-500" /> {tip}
          </p>
        ))}
      </div>
    </Card>
  );
}

function AccountForm({ user, onRefreshUser }) {
  const { toast } = useToast();
  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    phone: user?.phone || "",
  });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setSaving(true);
    try {
      await api.put("/auth/me", {
        full_name: form.full_name.trim(),
        phone: form.phone || null,
      });
      await onRefreshUser?.();
      toast({ title: "Account updated", message: "Your contact details have been saved." });
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card>
      <CardHeader
        title="Account details"
        description="Update the name and contact number associated with your login."
      />
      <form onSubmit={submit} className="mt-5 space-y-4">
        {error && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-[13px] font-medium text-rose-300">
            {error}
          </div>
        )}
        <div className="grid gap-4 sm:grid-cols-2">
          <Input
            id="account_name"
            label="Full name"
            icon={UserRound}
            value={form.full_name}
            onChange={(event) => setForm({ ...form, full_name: event.target.value })}
            required
          />
          <Input
            id="account_email"
            label="Email address"
            icon={Mail}
            value={user?.email || ""}
            disabled
            hint="Login emails can only be changed by an administrator."
          />
          <Input
            id="account_phone"
            label="Phone number"
            icon={Phone}
            value={form.phone}
            onChange={(event) => setForm({ ...form, phone: event.target.value })}
          />
          <div>
            <p className="field-label">Account status</p>
            <div className="flex h-10 items-center gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-3.5 text-[13px] text-slate-300">
              <BadgeCheck size={15} className="text-emerald-400" />
              {user?.is_active ? "Account active" : "Account deactivated"}
            </div>
          </div>
        </div>
        <div className="flex justify-end border-t border-slate-100 pt-4">
          <Button type="submit" icon={Save} loading={saving}>
            Save details
          </Button>
        </div>
      </form>
    </Card>
  );
}

function SecurityCard() {
  const { toast } = useToast();
  const [form, setForm] = useState({ current: "", next: "", confirm: "" });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    if (form.next !== form.confirm) {
      setError("New passwords do not match.");
      return;
    }
    if (form.next.length < 8) {
      setError("Password must be at least 8 characters with a letter and a number.");
      return;
    }
    setSaving(true);
    try {
      await api.post("/auth/change-password", {
        current_password: form.current,
        new_password: form.next,
      });
      toast({ title: "Password updated", message: "Use your new password next time you sign in." });
      setForm({ current: "", next: "", confirm: "" });
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Card>
      <CardHeader title="Security" description="Change your CampusHire password" />
      <form onSubmit={submit} className="mt-4 space-y-3.5">
        {error && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-[12px] font-medium text-rose-300">
            {error}
          </div>
        )}
        <Input
          id="current_password"
          label="Current password"
          type="password"
          icon={KeyRound}
          autoComplete="current-password"
          value={form.current}
          onChange={(event) => setForm({ ...form, current: event.target.value })}
          required
        />
        <Input
          id="new_password"
          label="New password"
          type="password"
          icon={KeyRound}
          autoComplete="new-password"
          value={form.next}
          onChange={(event) => setForm({ ...form, next: event.target.value })}
          required
        />
        <Input
          id="confirm_new_password"
          label="Confirm new password"
          type="password"
          icon={KeyRound}
          autoComplete="new-password"
          value={form.confirm}
          onChange={(event) => setForm({ ...form, confirm: event.target.value })}
          required
        />
        <Button type="submit" variant="secondary" icon={KeyRound} loading={saving} className="w-full">
          Update password
        </Button>
      </form>
    </Card>
  );
}

function toForm(student) {
  return {
    full_name: student?.name || "",
    phone: student?.phone || "",
    enrollment_no: student?.enrollment_no || "",
    department: student?.department || "",
    cgpa: String(student?.cgpa ?? ""),
    backlogs: String(student?.backlogs ?? 0),
    graduation_year: String(student?.graduation_year ?? ""),
    skills: (student?.skills || []).join(", "),
    bio: student?.bio || "",
    linkedin_url: student?.linkedin_url || "",
  };
}
