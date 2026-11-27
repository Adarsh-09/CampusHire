import { useEffect, useState } from "react";
import api, { getErrorMessage } from "../../lib/api";
import { useToast } from "../../context/ToastContext";
import { Button, Input, Modal, Select, Textarea } from "../ui";

const EMPTY = {
  name: "",
  industry: "",
  contact_name: "",
  contact_email: "",
  contact_phone: "",
  location: "",
  website: "",
  description: "",
  recruitment_status: "Actively Hiring",
  account_email: "",
  password: "",
};

export default function CompanyFormModal({ open, onClose, company, onSaved, meta }) {
  const { toast } = useToast();
  const [form, setForm] = useState(EMPTY);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const editing = Boolean(company);

  useEffect(() => {
    if (!open) return;
    setError("");
    setForm(
      company
        ? {
            name: company.name || "",
            industry: company.industry || "",
            contact_name: company.contact_name || "",
            contact_email: company.contact_email || "",
            contact_phone: company.contact_phone || "",
            location: company.location || "",
            website: company.website || "",
            description: company.description || "",
            recruitment_status: company.recruitment_status || "Actively Hiring",
            account_email: "",
            password: "",
          }
        : EMPTY
    );
  }, [open, company]);

  const update = (field) => (event) =>
    setForm((current) => ({ ...current, [field]: event.target.value }));

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = {
        name: form.name.trim(),
        industry: form.industry.trim(),
        contact_name: form.contact_name.trim(),
        contact_email: form.contact_email.trim(),
        contact_phone: form.contact_phone || null,
        location: form.location || null,
        website: form.website || null,
        description: form.description || null,
        recruitment_status: form.recruitment_status,
      };
      if (!editing) {
        if (form.account_email) payload.account_email = form.account_email.trim();
        if (form.password) payload.password = form.password;
        await api.post("/companies", payload);
        toast({
          title: "Company added",
          message: form.account_email
            ? `Recruiter login created for ${form.account_email}.`
            : "Company saved. You can add a login later.",
        });
      } else {
        await api.put(`/companies/${company.id}`, payload);
        toast({ title: "Company updated", message: `${payload.name} has been updated.` });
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
      title={editing ? "Edit company" : "Add recruiting company"}
      description={
        editing
          ? "Update recruiter contact details and hiring status."
          : "Create the company profile and optionally issue a recruiter login."
      }
      size="lg"
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button onClick={submit} loading={loading}>
            {editing ? "Save changes" : "Add company"}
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
        <Input id="company_name" label="Company name" value={form.name} onChange={update("name")} required />
        <Input
          id="company_industry"
          label="Industry"
          value={form.industry}
          onChange={update("industry")}
          placeholder="Software Product"
          required
        />
        <Input
          id="contact_name"
          label="Contact person"
          value={form.contact_name}
          onChange={update("contact_name")}
          required
        />
        <Input
          id="contact_email"
          label="Contact email"
          type="email"
          value={form.contact_email}
          onChange={update("contact_email")}
          required
        />
        <Input
          id="contact_phone"
          label="Contact phone"
          value={form.contact_phone}
          onChange={update("contact_phone")}
        />
        <Input
          id="company_location"
          label="Location"
          value={form.location}
          onChange={update("location")}
          placeholder="Bengaluru, Karnataka"
        />
        <Input
          id="company_website"
          label="Website"
          value={form.website}
          onChange={update("website")}
          placeholder="https://company.com"
        />
        <Select
          id="recruitment_status"
          label="Recruitment status"
          options={meta?.recruitmentStatuses || ["Actively Hiring", "Paused", "Completed"]}
          value={form.recruitment_status}
          onChange={update("recruitment_status")}
        />
        <Textarea
          id="company_description"
          label="About the company"
          rows={3}
          value={form.description}
          onChange={update("description")}
          className="sm:col-span-2"
        />
        {!editing && (
          <div className="rounded-xl border border-brand-500/25 bg-brand-500/10 p-4 sm:col-span-2">
            <p className="text-[12px] font-semibold text-brand-300">Recruiter login (optional)</p>
            <p className="mt-0.5 text-[11.5px] text-slate-400">
              Create an account so the company can post jobs and manage applicants.
              Default password is Company@123 if left blank.
            </p>
            <div className="mt-3 grid gap-3 sm:grid-cols-2">
              <Input
                id="account_email"
                label="Login email"
                type="email"
                placeholder="talent@company.com"
                value={form.account_email}
                onChange={update("account_email")}
              />
              <Input
                id="account_password"
                label="Temporary password"
                type="text"
                placeholder="Company@123"
                value={form.password}
                onChange={update("password")}
              />
            </div>
          </div>
        )}
      </form>
    </Modal>
  );
}
