import { useRef, useState } from "react";
import { CheckCircle2, Download, FileText, UploadCloud } from "lucide-react";
import api, { getErrorMessage } from "../lib/api";
import useApi from "../lib/useApi";
import { useToast } from "../context/ToastContext";
import { downloadFile } from "../lib/download";
import { formatDate } from "../lib/format";
import {
  Badge,
  Button,
  Card,
  CardHeader,
  ErrorState,
  LoadingBlock,
  PageHeader,
} from "../components/ui";

export default function Resume() {
  const { toast } = useToast();
  const inputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [downloading, setDownloading] = useState(false);

  const { data: student, loading, error, refetch } = useApi(() =>
    api.get("/students/me").then((response) => ({ data: response.data.data }))
  );

  if (loading) return <LoadingBlock label="Loading your resume…" />;
  if (error) return <ErrorState error={error} onRetry={refetch} />;
  if (!student) return null;

  const handleUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (file.size > 5 * 1024 * 1024) {
      toast({
        type: "error",
        title: "File too large",
        message: "Resume must be 5 MB or smaller.",
      });
      return;
    }
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("resume", file);
      await api.post("/students/me/resume", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      toast({
        title: "Resume uploaded",
        message: `${file.name} is now visible to recruiters.`,
      });
      refetch();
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
    <div className="space-y-5">
      <PageHeader
        eyebrow="Documents & eligibility"
        title="Resume"
        description="Upload a PDF, DOC or DOCX up to 5 MB. Recruiters view this file when reviewing your applications."
      />

      <div className="grid gap-5 xl:grid-cols-12">
        <Card className="xl:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <CardHeader
              title="Current resume"
              description="PDF, DOC or DOCX up to 5 MB"
            />
            <Badge tone={student.has_resume ? "emerald" : "amber"} dot>
              {student.has_resume ? "Uploaded" : "Missing"}
            </Badge>
          </div>

          {student.has_resume ? (
            <div className="mt-5 rounded-xl border border-slate-200 p-4">
              <div className="flex flex-wrap items-center gap-3">
                <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-rose-500/15 text-rose-300">
                  <FileText size={20} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-[14px] font-semibold text-slate-800">
                    {student.resume_filename}
                  </p>
                  <p className="text-[11.5px] text-slate-500">
                    Uploaded {formatDate(student.resume_uploaded_at)}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Button
                    variant="secondary"
                    size="sm"
                    icon={Download}
                    loading={downloading}
                    onClick={handleDownload}
                  >
                    Download
                  </Button>
                  <Button
                    size="sm"
                    icon={UploadCloud}
                    loading={uploading}
                    onClick={() => inputRef.current?.click()}
                  >
                    Replace
                  </Button>
                </div>
              </div>
            </div>
          ) : (
            <button
              onClick={() => inputRef.current?.click()}
              disabled={uploading}
              className="mt-5 flex w-full flex-col items-center gap-2.5 rounded-xl border-2 border-dashed border-white/10 bg-[#0b0d14] px-4 py-12 text-center transition hover:border-brand-500/40 hover:bg-brand-500/10"
            >
              <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-slate-100 text-brand-600 shadow-sm">
                <UploadCloud size={22} />
              </span>
              <span className="text-[13.5px] font-semibold text-slate-800">
                {uploading ? "Uploading…" : "Upload your resume"}
              </span>
              <span className="text-[11.5px] leading-snug text-slate-500">
                Required for roles that mandate a resume in the eligibility engine.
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
        </Card>

        <Card className="xl:col-span-4">
          <CardHeader
            title="Resume checklist"
            description="Tips for placement readiness"
          />
          <div className="mt-4 space-y-2.5">
            {[
              "One-page resume recommended",
              "Include projects, internships and skills",
              "Use PDF format for consistent rendering",
              "Keep file size under 5 MB",
              "Recruiters see the latest file automatically",
            ].map((tip) => (
              <p key={tip} className="flex items-start gap-2 text-[12px] text-slate-500">
                <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-emerald-500" />
                <span>{tip}</span>
              </p>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
