# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary users are placement officers (admin), students, and recruiting companies, each in their own situation during a college placement season.

- Placement officers run the season from a single workspace: students, companies, jobs, eligibility, applications, and offer outcomes.
- Students browse open roles, check eligibility against their live profile, apply, track stages, and manage their profile and resume.
- Recruiting companies post roles, review only their own applicants, and move candidates through their pipeline.

## Product Purpose

CampusHire centralises the entire college placement season so placement cells stop coordinating through spreadsheets, email threads, and chat groups. It gives the placement cell one workspace and gives students and companies purpose-built portals. Success means one source of truth for student profiles, recruiter profiles, jobs, and outcomes; deterministic eligibility with exact rejection reasons; guardrails that reject duplicates, closed deadlines, ineligible candidates, and invalid status transitions; live placement analytics; and strict separation of duties by role.

## Positioning

Deterministic eligibility: every student sees the exact criterion that failed, not a generic "not eligible" message. Guardrails enforced server-side on every route. Strict separation of duties so each role sees only what it is permitted to. Live analytics for placement rate by department, package distribution, recruiter contribution, and pipeline health.

## Operating Context

Placement-season workflows: post and edit jobs, define eligibility criteria, review students per role with per-criterion pass/fail reasons, shortlist candidates, manage the full application pipeline with recruiter notes, create and publish placement results, run season reports with CSV export, and maintain student/company profiles and resumes. Authenticated JWT sessions with role claims; frontend route guards for UX only, never as the security boundary.

## Capabilities and Constraints

Capabilities: admin dashboard, student/company/job CRUD, eligibility engine, application pipeline, placement results, reports and analytics, profile and resume management, company profile, unauthorised and 404 handling. Constraints: JWT access tokens with 8-hour default expiry and role claims; server-side RBAC on every route; uniform JSON envelope and documented error catalogue; input validation for emails, phones, passwords, enums, numbers, dates, and file uploads; pagination, search, and filtering on collection endpoints; resume uploads restricted to PDF/DOC/DOCX under 5 MB; companies see only students who applied to their own jobs and manage only their own roles.

## Brand Commitments

Product name: CampusHire. No separate logo, wordmark, or exact color specs are binding; the incumbent code design system (React + Tailwind, dark theme, Inter / Space Grotesk / JetBrains Mono, ink / slate / navy / brand-orange / blue palette, surface and glass components) is the inherited visual authority and is documented rather than replaced.

## Evidence on Hand

README.md, feature set, screen and route inventory, 97 passing backend tests, passing frontend production build, validated MySQL migration DDL, realistic seeded dataset with downloadable PDF resumes, demo accounts for all three roles. No testimonials, customers, benchmarks, pricing, or licensing claims exist and none are fabricated here.

## Product Principles

1. One source of truth for student profiles, recruiter profiles, jobs, and outcomes.
2. Deterministic eligibility: every student sees the exact criterion that failed.
3. Guardrails first: duplicates, closed deadlines, ineligible candidates, and invalid status transitions are rejected by the API.
4. Strict separation of duties by role; frontend guards are UX only.
5. Live analytics for placement rate, package distribution, recruiter contribution, and pipeline health.
