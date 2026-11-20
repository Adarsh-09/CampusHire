import { useEffect, useState } from "react";
import api, { getErrorMessage } from "../../lib/api";
import { useToast } from "../../context/ToastContext";
import { Button, Input, Modal, Select } from "../ui";

const EMPTY = {
  full_name: "",
  email: "",
  enrollment_no: "",
  department: "",
  cgpa: "",
  backlogs: "0",
  graduation_year: "2026",
  phone: "",
  skills: "",
  password: "",
};

export default function StudentFormModal({ open, onClose, student, meta, onSaved }) {
  const { toast } = useToast();
  const [form, setForm] = useState(EMPTY);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const editing = Boolean(student);

  useEffect(() => {
    if (!open) return;
    setError("");
    setForm(
      student
        ? {
            full_name: student.name || "",
            email: student.email || "",
            enrollment_no: student.enrollment_no || "",
            department: student.department || "",
            cgpa: String(student.cgpa ?? ""),
            backlogs: String(student.backlogs ?? 0),
            graduation_year: String(student.graduation_year ?? 2026),
            phone: student.phone || "",
            skills: (student.skills || []).join(", "),
            password: "",
          }
        : EMPTY
    );
  }, [open, student]);

  const update = (field) => (event) =>
    setForm((current) => ({ ...current, [field]: event.target.value }));

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = {
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        enrollment_no: form.enrollment_no.trim(),
        department: form.department,
        cgpa: Number(form.cgpa),
        backlogs: Number(form.backlogs || 0),
        graduation_year: Number(form.graduation_year),
        phone: form.phone || null,
        skills: form.skills.split(",").map((skill) => skill.trim()).filter(Boolean),
      };
      if (form.password) payload.password = form.password;
      if (editing) {
        await api.put(`/students/${student.id}`, payload);
        toast({ title: "Student updated", message: `${payload.full_name}'s record has been saved.` });
      } else {
        await api.post("/students", payload);
        toast({
          title: "Student added",
          message: `Login created with ${payload.email}. Default password: Student@123 unless specified.`,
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
      title={editing ? "Edit student record" : "Add a new student"}
      description={
        editing
          ? "Update academic and contact information. Changes apply to eligibility checks immediately."
          : "Create a student profile and login. Academic data drives eligibility matching."
      }
      size="lg"
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button onClick={submit} loading={loading}>
            {editing ? "Save changes" : "Create student"}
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
        <Input
          id="student_name"
          label="Full name"
          value={form.full_name}
          onChange={update("full_name")}
          required
        />
        <Input
          id="student_email"
          label="Email"
          type="email"
          value={form.email}
          onChange={update("email")}
          required
        />
        <Input
          id="student_enrollment"
          label="Enrollment number"
          value={form.enrollment_no}
          onChange={update("enrollment_no")}
          required
        />
        <Input
          id="student_phone"
          label="Phone"
          value={form.phone}
          onChange={update("phone")}
        />
        <Select
          id="student_department"
          label="Department"
          placeholder="Select department"
          options={meta?.departments || []}
          value={form.department}
          onChange={update("department")}
          required
        />
        <Select
          id="student_year"
          label="Graduation year"
          options={(meta?.years || [2026]).map((year) => ({
            value: String(year),
            label: String(year),
          }))}
          value={form.graduation_year}
          onChange={update("graduation_year")}
          required
        />
        <Input
          id="student_cgpa"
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
          id="student_backlogs"
          label="Active backlogs"
          type="number"
          min="0"
          max="50"
          value={form.backlogs}
          onChange={update("backlogs")}
          required
        />
        <Input
          id="student_skills"
          label="Skills"
          hint="Separate with commas."
          placeholder="Python, React, SQL"
          value={form.skills}
          onChange={update("skills")}
          className="sm:col-span-2"
        />
        {!editing && (
          <Input
            id="student_password"
            label="Temporary password"
            type="text"
            placeholder="Leave blank to use Student@123"
            hint="At least 8 characters with a letter and a number."
            value={form.password}
            onChange={update("password")}
            className="sm:col-span-2"
          />
        )}
      </form>
    </Modal>
  );
}
