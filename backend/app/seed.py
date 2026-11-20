"""Realistic demonstration dataset for CampusHire.

Run with::

    flask seed           # only seeds an empty database
    flask seed-reset     # drops and recreates everything

All demo credentials are intentionally non-production and are shown on the
login screen. Secrets still come from environment variables.
"""
import random
from datetime import timedelta
from pathlib import Path

from .extensions import db
from .models import (
    Application,
    Company,
    EligibilityCriteria,
    JobOpportunity,
    PlacementResult,
    Student,
    User,
)
from .utils.time import utcnow

random.seed(42)

STUDENT_PASSWORD = "Student@123"
COMPANY_PASSWORD = "Company@123"
ADMIN_PASSWORD = "Admin@123"


def _resume_pdf(name: str, department: str) -> bytes:
    """Build a tiny valid one-page PDF so seeded resumes actually download."""
    lines = [
        f"{name}",
        f"{department} | CampusHire Demo Resume",
        "Email: student@campushire.edu | Phone: +91 90000 00000",
        "Skills: Problem solving, communication, teamwork",
        "Education: B.Tech, Class of 2026",
    ]
    text = "BT /F1 18 Tf 72 730 Td (" + lines[0] + ") Tj ET\n"
    y = 700
    for line in lines[1:]:
        safe = line.replace("(", "\\(").replace(")", "\\)")
        text += f"BT /F1 11 Tf 72 {y} Td ({safe}) Tj ET\n"
        y -= 20

    stream = text.encode("latin-1", "replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    header = b"%PDF-1.4\n"
    offsets = []
    body = b""
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(header) + len(body))
        body += f"{index} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_offset = len(header) + len(body)
    xref = (
        b"xref\n0 6\n0000000000 65535 f \n"
        + b"".join(f"{offset:010d} 00000 n \n".encode() for offset in offsets)
    )
    trailer = (
        b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n"
        + str(xref_offset).encode()
        + b"\n%%EOF"
    )
    return header + body + xref + trailer


STUDENTS = [
    {
        "name": "Aarav Mehta",
        "enrollment_no": "CS21B001",
        "department": "Computer Science",
        "cgpa": 8.9,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["Python", "React", "SQL", "Docker"],
        "bio": "Full-stack developer with a focus on clean APIs and intuitive interfaces.",
    },
    {
        "name": "Diya Sharma",
        "enrollment_no": "IT21B014",
        "department": "Information Technology",
        "cgpa": 8.4,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["Java", "Spring Boot", "MySQL", "REST APIs"],
        "bio": "Backend enthusiast who enjoys designing reliable, well-tested services.",
    },
    {
        "name": "Rohan Iyer",
        "enrollment_no": "CS21B022",
        "department": "Computer Science",
        "cgpa": 7.8,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["Python", "Flask", "Pandas", "Docker"],
        "bio": "Data-minded engineer building practical automation tools.",
    },
    {
        "name": "Ananya Nair",
        "enrollment_no": "EC21B007",
        "department": "Electronics & Communication",
        "cgpa": 8.1,
        "backlogs": 1,
        "graduation_year": 2026,
        "skills": ["Embedded C", "IoT", "Python", "MATLAB"],
        "bio": "Embedded systems enthusiast with hands-on IoT project experience.",
    },
    {
        "name": "Kabir Singh",
        "enrollment_no": "ME21B031",
        "department": "Mechanical Engineering",
        "cgpa": 7.2,
        "backlogs": 2,
        "graduation_year": 2026,
        "skills": ["AutoCAD", "SolidWorks", "MATLAB"],
        "bio": "Design and manufacturing intern with a passion for sustainable mobility.",
    },
    {
        "name": "Ishita Rao",
        "enrollment_no": "IT21B003",
        "department": "Information Technology",
        "cgpa": 9.1,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["React", "TypeScript", "Node.js", "Figma"],
        "bio": "Product-focused frontend engineer who cares about accessibility.",
    },
    {
        "name": "Aditya Verma",
        "enrollment_no": "CS21B044",
        "department": "Computer Science",
        "cgpa": 6.7,
        "backlogs": 1,
        "graduation_year": 2026,
        "skills": ["C++", "Data Structures", "Git"],
        "bio": "Competitive programmer strengthening my systems fundamentals.",
    },
    {
        "name": "Sneha Kulkarni",
        "enrollment_no": "EC21B019",
        "department": "Electronics & Communication",
        "cgpa": 7.9,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["Verilog", "MATLAB", "Python", "Robotics"],
        "bio": "Hardware-software interface engineer with a robotics capstone.",
    },
    {
        "name": "Arjun Menon",
        "enrollment_no": "EE21B011",
        "department": "Electrical Engineering",
        "cgpa": 7.4,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["Power Systems", "Python", "PLC", "SCADA"],
        "bio": "Interested in smart grids and industrial automation.",
    },
    {
        "name": "Meera Joshi",
        "enrollment_no": "CE21B005",
        "department": "Civil Engineering",
        "cgpa": 8.0,
        "backlogs": 0,
        "graduation_year": 2026,
        "skills": ["AutoCAD", "STAAD Pro", "Project Management"],
        "bio": "Sustainable infrastructure enthusiast with site internship experience.",
    },
    {
        "name": "Vivaan Desai",
        "enrollment_no": "CS22B009",
        "department": "Computer Science",
        "cgpa": 8.6,
        "backlogs": 0,
        "graduation_year": 2027,
        "skills": ["Go", "Kubernetes", "AWS", "Terraform"],
        "bio": "Cloud-native developer building side projects on Kubernetes.",
    },
    {
        "name": "Tara Gupta",
        "enrollment_no": "IT22B021",
        "department": "Information Technology",
        "cgpa": 7.5,
        "backlogs": 1,
        "graduation_year": 2027,
        "skills": ["SQL", "Power BI", "Excel", "Python"],
        "bio": "Aspiring business analyst who enjoys turning data into decisions.",
    },
    {
        "name": "Neil Kapoor",
        "enrollment_no": "ME22B016",
        "department": "Mechanical Engineering",
        "cgpa": 6.9,
        "backlogs": 3,
        "graduation_year": 2027,
        "skills": ["CAD", "Manufacturing", "Lean Six Sigma"],
        "bio": "Hands-on manufacturing intern exploring operations roles.",
    },
    {
        "name": "Zoya Khan",
        "enrollment_no": "CS22B033",
        "department": "Computer Science",
        "cgpa": 8.2,
        "backlogs": 0,
        "graduation_year": 2027,
        "skills": ["Python", "Machine Learning", "TensorFlow", "SQL"],
        "bio": "ML practitioner focused on responsible, explainable models.",
    },
]

COMPANIES = [
    {
        "name": "Technova Systems",
        "industry": "Software Product",
        "description": "Technova builds developer productivity platforms used by engineering teams across 30 countries. We are a product-first company with a strong engineering culture.",
        "website": "https://technova.example.com",
        "location": "Bengaluru, Karnataka",
        "contact_name": "Priya Raman",
        "contact_email": "talent@technova.com",
        "contact_phone": "+91 80 4123 8890",
        "recruitment_status": "Actively Hiring",
    },
    {
        "name": "FinEdge Capital",
        "industry": "Financial Services",
        "description": "A technology-led investment firm modernising wealth management for young professionals.",
        "website": "https://finedge.example.com",
        "location": "Mumbai, Maharashtra",
        "contact_name": "Rahul Bose",
        "contact_email": "careers@finedge.capital",
        "contact_phone": "+91 22 6789 4410",
        "recruitment_status": "Actively Hiring",
    },
    {
        "name": "CloudSphere Technologies",
        "industry": "Cloud Infrastructure",
        "description": "CloudSphere helps enterprises modernise their infrastructure with secure, observable cloud platforms.",
        "website": "https://cloudsphere.example.com",
        "location": "Hyderabad, Telangana",
        "contact_name": "Neha Varma",
        "contact_email": "hiring@cloudsphere.io",
        "contact_phone": "+91 40 3344 7788",
        "recruitment_status": "Actively Hiring",
    },
    {
        "name": "Lumina Analytics",
        "industry": "Data & Analytics",
        "description": "Lumina turns messy operational data into decision-ready dashboards for retail and logistics teams.",
        "website": "https://luminaanalytics.example.com",
        "location": "Pune, Maharashtra",
        "contact_name": "Sanjay Patel",
        "contact_email": "people@luminaanalytics.com",
        "contact_phone": "+91 20 4455 1122",
        "recruitment_status": "Actively Hiring",
    },
    {
        "name": "Vertex Robotics",
        "industry": "Robotics & Automation",
        "description": "Vertex designs autonomous mobile robots for warehouses and precision agriculture.",
        "website": "https://vertexrobotics.example.in",
        "location": "Chennai, Tamil Nadu",
        "contact_name": "Lakshmi Narayanan",
        "contact_email": "hr@vertexrobotics.in",
        "contact_phone": "+91 44 2233 9090",
        "recruitment_status": "Actively Hiring",
    },
    {
        "name": "OrbitPay",
        "industry": "Fintech",
        "description": "OrbitPay builds inclusive payment infrastructure for small merchants across India.",
        "website": "https://orbitpay.example.com",
        "location": "Gurugram, Haryana",
        "contact_name": "Ayesha Siddiqui",
        "contact_email": "talent@orbitpay.com",
        "contact_phone": "+91 124 556 7788",
        "recruitment_status": "Actively Hiring",
    },
    {
        "name": "Nimbus Health",
        "industry": "Healthcare Technology",
        "description": "Nimbus Health digitises patient journeys for mid-sized hospitals with a focus on reliability and privacy.",
        "website": "https://nimbushealth.example.com",
        "location": "Kochi, Kerala",
        "contact_name": "Dr. Anil Thomas",
        "contact_email": "careers@nimbushealth.com",
        "contact_phone": "+91 484 220 3344",
        "recruitment_status": "Paused",
    },
    {
        "name": "GreenGrid Energy",
        "industry": "Renewable Energy",
        "description": "GreenGrid develops distributed solar and storage projects for campuses and industrial parks.",
        "website": "https://greengrid.example.energy",
        "location": "Ahmedabad, Gujarat",
        "contact_name": "Kavita Shah",
        "contact_email": "jobs@greengrid.energy",
        "contact_phone": "+91 79 6611 2200",
        "recruitment_status": "Actively Hiring",
    },
]

JOBS = [
    {
        "company": "Technova Systems",
        "title": "Software Engineer",
        "description": "Join the core platform team to build scalable services and polished developer experiences. You will own features end to end, from design review to production monitoring.",
        "responsibilities": [
            "Design and ship APIs used by thousands of developers",
            "Write maintainable, well-tested code",
            "Participate in design reviews and on-call rotations",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Bengaluru",
        "package_lpa": 18.0,
        "openings": 6,
        "deadline_days": 24,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.5,
            "max_backlogs": 0,
            "allowed_branches": ["Computer Science", "Information Technology"],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Strong fundamentals in data structures and one backend language. Portfolio or GitHub preferred.",
        },
    },
    {
        "company": "Technova Systems",
        "title": "Backend Developer Intern",
        "description": "A six-month internship on the identity and access team. High-performing interns receive a full-time offer.",
        "responsibilities": [
            "Build internal services in Python",
            "Write integration tests and documentation",
        ],
        "job_type": "Internship",
        "work_mode": "Hybrid",
        "location": "Bengaluru",
        "package_lpa": 6.0,
        "openings": 4,
        "deadline_days": 18,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.0,
            "max_backlogs": 1,
            "allowed_branches": ["Computer Science", "Information Technology"],
            "graduation_year": 2027,
            "requires_resume": True,
            "additional_requirements": "Available for a six-month in-office internship starting January.",
        },
    },
    {
        "company": "FinEdge Capital",
        "title": "Graduate Trainee",
        "description": "Rotational programme across engineering, product and operations for graduating students from all branches.",
        "responsibilities": [
            "Rotate across three business pods",
            "Ship a measurable process improvement each quarter",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Mumbai",
        "package_lpa": 9.5,
        "openings": 10,
        "deadline_days": 30,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 6.5,
            "max_backlogs": 1,
            "allowed_branches": [],
            "graduation_year": 2026,
            "requires_resume": False,
            "additional_requirements": "Excellent communication and analytical reasoning.",
        },
    },
    {
        "company": "CloudSphere Technologies",
        "title": "Frontend Engineer",
        "description": "Own the customer console experience using React and TypeScript. You will work closely with design and platform teams.",
        "responsibilities": [
            "Build accessible, responsive interfaces",
            "Improve frontend performance and observability",
        ],
        "job_type": "Full-time",
        "work_mode": "Hybrid",
        "location": "Hyderabad",
        "package_lpa": 14.0,
        "openings": 3,
        "deadline_days": 21,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.0,
            "max_backlogs": 0,
            "allowed_branches": [
                "Computer Science",
                "Information Technology",
                "Electronics & Communication",
            ],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Link to a deployed project or portfolio is required.",
        },
    },
    {
        "company": "Lumina Analytics",
        "title": "Data Analyst",
        "description": "Partner with retail clients to translate ambiguous questions into clear dashboards and recommendations.",
        "responsibilities": [
            "Write SQL and Python analysis",
            "Build and maintain Power BI dashboards",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Pune",
        "package_lpa": 10.5,
        "openings": 4,
        "deadline_days": 27,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.0,
            "max_backlogs": 1,
            "allowed_branches": [],
            "graduation_year": None,
            "requires_resume": True,
            "additional_requirements": "Comfortable presenting insights to non-technical stakeholders.",
        },
    },
    {
        "company": "OrbitPay",
        "title": "Risk Analyst",
        "description": "Work with the risk team to detect fraud patterns and improve decision rules for merchant onboarding.",
        "responsibilities": [
            "Analyse transaction patterns",
            "Document and tune risk rules",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Gurugram",
        "package_lpa": 11.0,
        "openings": 2,
        "deadline_days": 15,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.2,
            "max_backlogs": 1,
            "allowed_branches": [
                "Computer Science",
                "Information Technology",
                "Electronics & Communication",
            ],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Interest in fintech risk and statistical reasoning.",
        },
    },
    {
        "company": "Vertex Robotics",
        "title": "Robotics Engineer",
        "description": "Develop navigation and perception modules for autonomous warehouse robots.",
        "responsibilities": [
            "Prototype perception pipelines",
            "Run field tests and document results",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Chennai",
        "package_lpa": 12.0,
        "openings": 3,
        "deadline_days": 20,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.0,
            "max_backlogs": 0,
            "allowed_branches": [
                "Electronics & Communication",
                "Mechanical Engineering",
                "Electrical Engineering",
            ],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Hands-on ROS or embedded robotics project required.",
        },
    },
    {
        "company": "Nimbus Health",
        "title": "QA Engineer",
        "description": "Ensure the reliability of patient-facing applications through thoughtful manual and automated testing.",
        "responsibilities": [
            "Write test plans and regression suites",
            "Automate critical patient journeys",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Kochi",
        "package_lpa": 7.5,
        "openings": 5,
        "deadline_days": 35,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 6.0,
            "max_backlogs": 2,
            "allowed_branches": [],
            "graduation_year": None,
            "requires_resume": False,
            "additional_requirements": "Detail-oriented with strong written communication.",
        },
    },
    {
        "company": "Technova Systems",
        "title": "Product Design Intern",
        "description": "Work with senior designers on onboarding and activation experiences for the developer platform.",
        "responsibilities": [
            "Create wireframes and prototypes",
            "Run usability sessions and synthesise findings",
        ],
        "job_type": "Internship",
        "work_mode": "Remote",
        "location": "Remote",
        "package_lpa": 4.8,
        "openings": 2,
        "deadline_days": 12,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 6.5,
            "max_backlogs": 1,
            "allowed_branches": [],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Portfolio with at least two end-to-end case studies.",
        },
    },
    {
        "company": "CloudSphere Technologies",
        "title": "Cloud Engineer",
        "description": "Build resilient infrastructure automation for multi-tenant cloud environments.",
        "responsibilities": [
            "Manage Kubernetes clusters with Terraform",
            "Improve observability and incident response",
        ],
        "job_type": "Full-time",
        "work_mode": "Hybrid",
        "location": "Hyderabad",
        "package_lpa": 16.0,
        "openings": 2,
        "deadline_days": 26,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.8,
            "max_backlogs": 0,
            "allowed_branches": ["Computer Science", "Information Technology"],
            "graduation_year": None,
            "requires_resume": True,
            "additional_requirements": "Linux fundamentals and one cloud certification preferred.",
        },
    },
    {
        "company": "FinEdge Capital",
        "title": "Business Analyst",
        "description": "Support the wealth advisory pod with market research, reporting and client insight generation.",
        "responsibilities": [
            "Prepare weekly performance reports",
            "Model customer cohorts in Excel and SQL",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Mumbai",
        "package_lpa": 8.5,
        "openings": 3,
        "deadline_days": 32,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 6.5,
            "max_backlogs": 2,
            "allowed_branches": [],
            "graduation_year": 2026,
            "requires_resume": False,
            "additional_requirements": "Strong Excel and presentation skills.",
        },
    },
    {
        "company": "GreenGrid Energy",
        "title": "Sustainability Analyst",
        "description": "Quantify the impact of solar and storage projects and support project financing submissions.",
        "responsibilities": [
            "Build energy yield and carbon savings models",
            "Prepare project documentation",
        ],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Ahmedabad",
        "package_lpa": 9.0,
        "openings": 2,
        "deadline_days": 28,
        "status": "Open",
        "eligibility": {
            "min_cgpa": 7.0,
            "max_backlogs": 1,
            "allowed_branches": [],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Interest in renewable energy and quantitative analysis.",
        },
    },
    {
        "company": "Technova Systems",
        "title": "Android Developer",
        "description": "Build the next generation of the Technova mobile companion app.",
        "responsibilities": ["Ship Kotlin features", "Improve app startup performance"],
        "job_type": "Full-time",
        "work_mode": "On-campus",
        "location": "Bengaluru",
        "package_lpa": 15.0,
        "openings": 2,
        "deadline_days": -14,
        "status": "Closed",
        "eligibility": {
            "min_cgpa": 7.5,
            "max_backlogs": 0,
            "allowed_branches": ["Computer Science", "Information Technology"],
            "graduation_year": 2026,
            "requires_resume": True,
            "additional_requirements": "Published Android app preferred.",
        },
    },
]

# (student enrollment, company, job title, status, days ago, recruiter note)
APPLICATIONS = [
    ("CS21B001", "Technova Systems", "Software Engineer", "Selected", 92, "Outstanding system design discussion."),
    ("CS21B001", "CloudSphere Technologies", "Cloud Engineer", "Interview", 24, "Technical round scheduled for next week."),
    ("CS21B001", "FinEdge Capital", "Graduate Trainee", "Rejected", 70, "Strong profile but limited finance exposure."),
    ("IT21B014", "FinEdge Capital", "Graduate Trainee", "Selected", 88, "Excellent analytical case presentation."),
    ("IT21B014", "Technova Systems", "Software Engineer", "Under Review", 12, None),
    ("IT21B014", "OrbitPay", "Risk Analyst", "Applied", 5, None),
    ("CS21B022", "Lumina Analytics", "Data Analyst", "Selected", 80, "Great SQL depth and clear communication."),
    ("CS21B022", "FinEdge Capital", "Graduate Trainee", "Rejected", 60, "Role requires stronger financial modelling."),
    ("EC21B007", "OrbitPay", "Risk Analyst", "Selected", 75, "Strong quantitative reasoning."),
    ("EC21B007", "Vertex Robotics", "Robotics Engineer", "Shortlisted", 10, "Portfolio shortlisted for technical review."),
    ("EC21B007", "Nimbus Health", "QA Engineer", "Applied", 4, None),
    ("ME21B031", "GreenGrid Energy", "Sustainability Analyst", "Under Review", 9, None),
    ("ME21B031", "Nimbus Health", "QA Engineer", "Rejected", 40, "Not enough testing experience."),
    ("IT21B003", "CloudSphere Technologies", "Frontend Engineer", "Selected", 78, "Exceptional frontend portfolio."),
    ("IT21B003", "Technova Systems", "Software Engineer", "Interview", 18, "Moved to final panel."),
    ("CS21B044", "FinEdge Capital", "Graduate Trainee", "Applied", 6, None),
    ("CS21B044", "Nimbus Health", "QA Engineer", "Under Review", 8, None),
    ("EC21B019", "Vertex Robotics", "Robotics Engineer", "Selected", 72, "Strong ROS project and field test results."),
    ("EC21B019", "CloudSphere Technologies", "Cloud Engineer", "Applied", 3, None),
    ("EE21B011", "GreenGrid Energy", "Sustainability Analyst", "Shortlisted", 11, "Shortlisted for panel interview."),
    ("EE21B011", "Nimbus Health", "QA Engineer", "Applied", 2, None),
    ("CE21B005", "FinEdge Capital", "Business Analyst", "Interview", 14, "Final round with business head."),
    ("CE21B005", "GreenGrid Energy", "Sustainability Analyst", "Applied", 1, None),
    ("CS22B009", "CloudSphere Technologies", "Cloud Engineer", "Selected", 65, "Strong Kubernetes and Terraform depth."),
    ("CS22B009", "Technova Systems", "Backend Developer Intern", "Under Review", 7, None),
    ("IT22B021", "Nimbus Health", "QA Engineer", "Selected", 58, "Detail-oriented with excellent test documentation."),
    ("IT22B021", "Lumina Analytics", "Data Analyst", "Applied", 3, None),
    ("CS22B033", "Lumina Analytics", "Data Analyst", "Interview", 16, "ML case study presentation scheduled."),
    ("CS22B033", "OrbitPay", "Risk Analyst", "Applied", 2, None),
    ("ME22B016", "GreenGrid Energy", "Sustainability Analyst", "Applied", 5, None),
]

# (student enrollment, company, job, offer days ago, notes)
PLACEMENTS = [
    ("CS21B001", "Technova Systems", "Software Engineer", 88, "Accepted offer for the platform team."),
    ("IT21B014", "FinEdge Capital", "Graduate Trainee", 84, "Joining the wealth advisory rotation."),
    ("CS21B022", "Lumina Analytics", "Data Analyst", 76, "Offer accepted after final round."),
    ("EC21B007", "OrbitPay", "Risk Analyst", 71, "Accepted risk analytics role."),
    ("IT21B003", "CloudSphere Technologies", "Frontend Engineer", 74, "Accepted frontend offer."),
    ("EC21B019", "Vertex Robotics", "Robotics Engineer", 68, "Accepted robotics engineering offer."),
    ("CS22B009", "CloudSphere Technologies", "Cloud Engineer", 60, "Accepted cloud engineering offer."),
    ("IT22B021", "Nimbus Health", "QA Engineer", 52, "Accepted QA engineering offer."),
]


def _split_name(full_name: str):
    parts = full_name.lower().split()
    return ".".join(parts)


def seed_data(reset: bool = False) -> str:
    """Seed the database. Returns a human-readable summary."""
    if reset:
        db.drop_all()
        db.create_all()

    if User.query.filter_by(email="admin@campushire.edu").first() and not reset:
        return "Database already contains demo data. Use `flask seed-reset` to rebuild it."

    created = {"students": 0, "companies": 0, "jobs": 0, "applications": 0, "placements": 0}

    # -- admin ------------------------------------------------------------
    admin = User.query.filter_by(email="admin@campushire.edu").first()
    if admin is None:
        admin = User(
            email="admin@campushire.edu",
            role="admin",
            full_name="Dr. Meera Krishnan",
            phone="+91 98450 11223",
        )
        admin.set_password(ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.flush()

    # -- students ---------------------------------------------------------
    students = {}
    from flask import current_app

    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)

    for index, spec in enumerate(STUDENTS):
        email = f"{_split_name(spec['name'])}@student.campushire.edu"
        user = User.query.filter_by(email=email).first()
        if user is None:
            user = User(
                email=email,
                role="student",
                full_name=spec["name"],
                phone=f"+91 9{800000000 + index * 137:09d}"[:16],
                is_active=True,
            )
            user.set_password(STUDENT_PASSWORD)
            db.session.add(user)
            db.session.flush()
        student = user.student
        if student is None:
            student = Student(
                user_id=user.id,
                enrollment_no=spec["enrollment_no"],
                department=spec["department"],
                cgpa=spec["cgpa"],
                backlogs=spec["backlogs"],
                graduation_year=spec["graduation_year"],
                skills=spec["skills"],
                bio=spec["bio"],
                linkedin_url=f"https://linkedin.com/in/{_split_name(spec['name'])}",
            )
            db.session.add(student)
            db.session.flush()
            created["students"] += 1

        if not student.resume_path:
            pdf_path = upload_dir / f"seed-{spec['enrollment_no'].lower()}.pdf"
            if not pdf_path.exists():
                pdf_path.write_bytes(_resume_pdf(spec["name"], spec["department"]))
            student.resume_filename = f"{spec['name'].replace(' ', '_')}_Resume.pdf"
            student.resume_path = str(pdf_path)
            student.resume_uploaded_at = utcnow() - timedelta(days=30 - index)
        students[spec["enrollment_no"]] = student

    # -- companies --------------------------------------------------------
    companies = {}
    for index, spec in enumerate(COMPANIES):
        email = spec["contact_email"]
        user = User.query.filter_by(email=email).first()
        company = user.company if user else None
        if user is None:
            user = User(
                email=email,
                role="company",
                full_name=spec["contact_name"],
                phone=spec["contact_phone"],
                is_active=True,
            )
            user.set_password(COMPANY_PASSWORD)
            db.session.add(user)
            db.session.flush()
        if company is None:
            company = Company(
                user_id=user.id,
                name=spec["name"],
                industry=spec["industry"],
                description=spec["description"],
                website=spec["website"],
                location=spec["location"],
                contact_name=spec["contact_name"],
                contact_email=spec["contact_email"],
                contact_phone=spec["contact_phone"],
                recruitment_status=spec["recruitment_status"],
            )
            db.session.add(company)
            db.session.flush()
            created["companies"] += 1
        companies[spec["name"]] = company

    # -- jobs -------------------------------------------------------------
    jobs = {}
    now = utcnow()
    for spec in JOBS:
        company = companies[spec["company"]]
        existing = JobOpportunity.query.filter_by(
            company_id=company.id, title=spec["title"]
        ).first()
        if existing:
            jobs[(spec["company"], spec["title"])] = existing
            continue
        job = JobOpportunity(
            company_id=company.id,
            title=spec["title"],
            description=spec["description"],
            responsibilities=spec["responsibilities"],
            job_type=spec["job_type"],
            work_mode=spec["work_mode"],
            location=spec["location"],
            package_lpa=spec["package_lpa"],
            openings=spec["openings"],
            deadline=now + timedelta(days=spec["deadline_days"]),
            status=spec["status"],
            created_by=admin.id,
            created_at=now - timedelta(days=40),
        )
        rules = spec["eligibility"]
        job.eligibility = EligibilityCriteria(
            min_cgpa=rules["min_cgpa"],
            max_backlogs=rules["max_backlogs"],
            allowed_branches=rules["allowed_branches"],
            graduation_year=rules["graduation_year"],
            requires_resume=rules["requires_resume"],
            additional_requirements=rules["additional_requirements"],
        )
        db.session.add(job)
        db.session.flush()
        jobs[(spec["company"], spec["title"])] = job
        created["jobs"] += 1

    # -- applications -----------------------------------------------------
    applications = {}
    for enrollment, company_name, title, status, days_ago, note in APPLICATIONS:
        student = students[enrollment]
        job = jobs[(company_name, title)]
        existing = Application.query.filter_by(job_id=job.id, student_id=student.id).first()
        if existing:
            applications[(enrollment, company_name, title)] = existing
            continue
        applied_at = now - timedelta(days=days_ago)
        application = Application(
            job_id=job.id,
            student_id=student.id,
            status=status,
            applied_at=applied_at,
            status_updated_at=applied_at + timedelta(days=min(5, days_ago // 3)),
            cover_note=f"I am excited about the {title} role at {company_name} and believe my "
            f"background in {student.department} aligns well with the team's goals.",
            recruiter_note=note,
        )
        db.session.add(application)
        db.session.flush()
        applications[(enrollment, company_name, title)] = application
        created["applications"] += 1

    # -- placements -------------------------------------------------------
    for enrollment, company_name, title, days_ago, notes in PLACEMENTS:
        student = students[enrollment]
        job = jobs[(company_name, title)]
        existing = PlacementResult.query.filter_by(
            student_id=student.id, job_id=job.id
        ).first()
        if existing:
            continue
        db.session.add(
            PlacementResult(
                student_id=student.id,
                company_id=job.company_id,
                job_id=job.id,
                role_title=job.title,
                package_lpa=job.package_lpa,
                location=job.location,
                offer_date=(now - timedelta(days=days_ago)).date(),
                is_published=True,
                notes=notes,
            )
        )
        created["placements"] += 1

    db.session.commit()

    return (
        "CampusHire demo data ready.\n"
        f"  Students: {Student.query.count()} (new: {created['students']})\n"
        f"  Companies: {Company.query.count()} (new: {created['companies']})\n"
        f"  Jobs: {JobOpportunity.query.count()} (new: {created['jobs']})\n"
        f"  Applications: {Application.query.count()} (new: {created['applications']})\n"
        f"  Placements: {PlacementResult.query.count()} (new: {created['placements']})\n"
        "\nDemo accounts:\n"
        f"  Admin    admin@campushire.edu / {ADMIN_PASSWORD}\n"
        f"  Student  aarav.mehta@student.campushire.edu / {STUDENT_PASSWORD}\n"
        f"  Company  talent@technova.com / {COMPANY_PASSWORD}\n"
    )
