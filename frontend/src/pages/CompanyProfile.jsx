import { useEffect, useState } from "react";
import {
  BadgeCheck,
  BriefcaseBusiness,
  Building2,
  Globe,
  Mail,
  MapPin,
  Phone,
  Save,
  Trophy,
  UserRound,
  Users,
} from "lucide-react";
import api, { getErrorMessage } from "../lib/api";
import useApi from "../lib/useApi";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import {
  Avatar,
  Badge,
  Button,
  Card,
  CardHeader,
  ErrorState,
  Input,
  LoadingBlock,
  Select,
  Textarea,
} from "../components/ui";

const RECRUITMENT_TONE = {
  "Actively Hiring": "emerald",
  Paused: "amber",
  Completed: "slate",
};

export default function CompanyProfile() {
  const { user, refreshUser } = useAuth();
  const { toast } = useToast();
  const { data: company, loading, error, refetch } = useApi(() =>
    api.get("/companies/me").then((response) => ({ data: response.data.data }))
  );
  const [meta, setMeta] = useState({ recruitmentStatuses: [] });
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState("");

  useEffect(() => {
    api
      .get("/meta")
      .then((response) => setMeta({ recruitmentStatuses: response.data.data.recruitment_statuses }))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!company) return;
    setForm({
      name: company.name || "",
      industry: company.industry || "",
      contact_name: company.contact_name || "",
      contact_email: company.contact_email || "",
      contact_phone: company.contact_phone || "",
      location: company.location || "",
      website: company.website || "",
      description: company.description || "",
      recruitment_status: company.recruitment_status || "Actively Hiring",
    });
  }, [company]);

  if (loading || !form) return <LoadingBlock label="Loading company profile…" />;
  if (error) return <ErrorState error={error} onRetry={refetch} />;

  const update = (field) => (event) =>
    setForm((current) => ({ ...current, [field]: event.target.value }));

  const submit = async (event) => {
    event.preventDefault();
    setFormError("");
    setSaving(true);
    try {
      await api.put("/companies/me", {
        ...form,
        contact_phone: form.contact_phone || null,
        location: form.location || null,
        website: form.website || null,
        description: form.description || null,
      });
      await refreshUser?.();
      toast({ title: "Company profile updated", message: "Recruiters and students now see the latest details." });
      refetch();
    } catch (err) {
      setFormError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-5">
      <Card padded={false} className="overflow-hidden">
        <div className="relative h-24 bg-gradient-to-r from-violet-950 via-navy-900 to-brand-900">
          <div className="absolute inset-0 opacity-20 [background-image:radial-gradient(circle_at_80%_10%,white,transparent_45%)]" />
        </div>
        <div className="flex flex-wrap items-end gap-4 px-5 pb-5">
          <div className="-mt-9 rounded-2xl ring-4 ring-slate-100">
            <Avatar name={company.name} size="xl" square />
          </div>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="font-display text-xl font-bold text-slate-900">{company.name}</h1>
              <Badge tone={RECRUITMENT_TONE[company.recruitment_status] || "neutral"} dot>
                {company.recruitment_status}
              </Badge>
            </div>
            <div className="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-[12px] text-slate-500">
              <span className="inline-flex items-center gap-1.5">
                <Building2 size={13} /> {company.industry}
              </span>
              {company.location && (
                <span className="inline-flex items-center gap-1.5">
                  <MapPin size={13} /> {company.location}
                </span>
              )}
              {company.website && (
                <a
                  href={company.website}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 font-medium text-brand-600 hover:text-brand-700"
                >
                  <Globe size={13} /> Website
                </a>
              )}
            </div>
          </div>
          <div className="grid w-full grid-cols-3 gap-2 sm:w-auto">
            {[
              { icon: BriefcaseBusiness, label: "Roles", value: company.job_count ?? 0 },
              { icon: Users, label: "Open", value: company.open_job_count ?? 0 },
              { icon: Trophy, label: "Offers", value: company.placement_count ?? 0 },
            ].map((stat) => (
              <div
                key={stat.label}
                className="rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-center"
              >
                <stat.icon size={14} className="mx-auto text-brand-600" />
                <p className="mt-1 font-display text-base font-bold text-slate-900">{stat.value}</p>
                <p className="text-[9.5px] font-semibold text-slate-400">
                  {stat.label}
                </p>
              </div>
            ))}
          </div>
        </div>
      </Card>

      <div className="grid gap-5 xl:grid-cols-12">
        <div className="xl:col-span-8">
          <Card>
            <CardHeader
              title="Company details"
              description="These details appear on every opportunity you post."
            />
            <form onSubmit={submit} className="mt-5 space-y-4">
              {formError && (
                <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5 text-[13px] font-medium text-rose-300">
                  {formError}
                </div>
              )}
              <div className="grid gap-4 sm:grid-cols-2">
                <Input
                  id="company_profile_name"
                  label="Company name"
                  icon={Building2}
                  value={form.name}
                  onChange={update("name")}
                  required
                />
                <Input
                  id="company_profile_industry"
                  label="Industry"
                  value={form.industry}
                  onChange={update("industry")}
                  required
                />
                <Input
                  id="company_contact_name"
                  label="Contact person"
                  icon={UserRound}
                  value={form.contact_name}
                  onChange={update("contact_name")}
                  required
                />
                <Input
                  id="company_contact_email"
                  label="Contact email"
                  type="email"
                  icon={Mail}
                  value={form.contact_email}
                  onChange={update("contact_email")}
                  required
                />
                <Input
                  id="company_contact_phone"
                  label="Contact phone"
                  icon={Phone}
                  value={form.contact_phone}
                  onChange={update("contact_phone")}
                />
                <Select
                  id="company_recruitment_status"
                  label="Recruitment status"
                  options={meta.recruitmentStatuses.length ? meta.recruitmentStatuses : ["Actively Hiring"]}
                  value={form.recruitment_status}
                  onChange={update("recruitment_status")}
                />
                <Input
                  id="company_profile_location"
                  label="Head office"
                  icon={MapPin}
                  value={form.location}
                  onChange={update("location")}
                />
                <Input
                  id="company_profile_website"
                  label="Website"
                  icon={Globe}
                  value={form.website}
                  onChange={update("website")}
                />
                <Textarea
                  id="company_profile_description"
                  label="About the company"
                  rows={4}
                  value={form.description}
                  onChange={update("description")}
                  className="sm:col-span-2"
                />
              </div>
              <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
                <p className="text-[11.5px] text-slate-500">
                  Signed in as {user?.full_name} · {user?.email}
                </p>
                <Button type="submit" icon={Save} loading={saving}>
                  Save company profile
                </Button>
              </div>
            </form>
          </Card>
        </div>

        <div className="space-y-5 xl:col-span-4">
          <Card>
            <CardHeader title="Why this matters" description="A complete profile builds student trust" />
            <div className="mt-4 space-y-3">
              {[
                {
                  icon: BadgeCheck,
                  title: "Verified recruiter presence",
                  body: "Students see your industry, location and hiring status on every role.",
                },
                {
                  icon: Users,
                  title: "Better applicant quality",
                  body: "Clear company descriptions help students self-select into the right roles.",
                },
                {
                  icon: Trophy,
                  title: "Accurate placement reporting",
                  body: "Offer outcomes are attributed to your company across all analytics.",
                },
              ].map((item) => (
                <div key={item.title} className="flex items-start gap-2.5 rounded-xl bg-slate-50 p-3">
                  <item.icon size={16} className="mt-0.5 shrink-0 text-brand-600" />
                  <div>
                    <p className="text-[12px] font-semibold text-slate-800">{item.title}</p>
                    <p className="mt-0.5 text-[11px] leading-relaxed text-slate-500">{item.body}</p>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {company.description && (
            <Card>
              <CardHeader title="Public overview" description="Shown to students" />
              <p className="mt-3 text-[12.5px] leading-relaxed text-slate-600">
                {company.description}
              </p>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
