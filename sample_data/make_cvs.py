"""Generate SYNTHETIC test CVs (fictional people, example.com emails) as PDF / DOCX / TXT.

Each CV has an `expected` tier that I set by hand from the job's rubric *before* running the model.
scripts/run_batch.py compares the model's recommendation with these labels.
Run: python sample_data/make_cvs.py
"""
import csv
from pathlib import Path

from docx import Document
from fpdf import FPDF

OUT = Path(__file__).resolve().parent / "cvs"

CVS = [
    # ---------- python-backend-engineer ----------
    dict(file="amara_okafor.pdf", job="python-backend-engineer", expected="shortlist",
         name="Amara Okafor", title="Senior Backend Engineer", loc="Lagos, Nigeria (remote)",
         summary="Backend engineer with 6 years building Python APIs for SaaS products.",
         exp=[("Senior Backend Engineer, Ledgerly (fintech SaaS)", "2022 - now",
               ["Designed FastAPI services handling 2M requests/day", "PostgreSQL schema design and Alembic migrations",
                "Moved deployments to Docker on AWS ECS; RDS and S3", "Celery + Redis for invoice processing jobs",
                "Raised pytest coverage from 40% to 85%; GitHub Actions CI"]),
              ("Python Developer, ShopGrid", "2019 - 2022",
               ["Django REST Framework APIs for a marketplace", "Code reviews for a team of 5"])],
         skills="Python, FastAPI, Django REST Framework, PostgreSQL, Docker, AWS, Celery, Redis, pytest, Git, GitHub Actions",
         edu="BSc Computer Science, University of Lagos, 2018"),
    dict(file="lukas_brandt.pdf", job="python-backend-engineer", expected="shortlist",
         name="Lukas Brandt", title="Backend Developer", loc="Lisbon, Portugal",
         summary="Backend developer, 4 years with Django and PostgreSQL; recently integrated LLM features.",
         exp=[("Backend Developer, Fieldnote (B2B SaaS)", "2021 - now",
               ["Django REST Framework APIs for 300 business customers", "PostgreSQL query tuning cut p95 latency by half",
                "Dockerised all services; GitHub Actions pipelines", "Built an OpenAI API summarisation feature",
                "Reviews pull requests in Git daily"])],
         skills="Python, Django, Django REST Framework, PostgreSQL, Docker, GitHub Actions, OpenAI API, pytest, Git",
         edu="BSc Informatics, University of Porto, 2020"),
    dict(file="priya_raman.docx", job="python-backend-engineer", expected="shortlist",
         name="Priya Raman", title="Software Engineer (Python)", loc="Bengaluru, India (remote, UK hours OK)",
         summary="Python engineer with 5 years in API development and cloud infrastructure.",
         exp=[("Software Engineer, CargoLink", "2020 - now",
               ["Built FastAPI and Flask microservices", "Led MySQL to PostgreSQL migration",
                "Docker and Kubernetes deployments on AWS", "RQ background workers; pytest suites; Git flow"])],
         skills="Python, FastAPI, Flask, PostgreSQL, MySQL, Docker, Kubernetes, AWS, RQ, pytest, Git",
         edu="B.Tech Computer Engineering, 2019"),
    dict(file="tomasz_nowak.pdf", job="python-backend-engineer", expected="shortlist",
         name="Tomasz Nowak", title="Lead Python Engineer", loc="Krakow, Poland",
         summary="8 years of Python; leads a team of 4 backend engineers.",
         exp=[("Lead Python Engineer, Travelio", "2020 - now",
               ["Django and FastAPI services, PostgreSQL, Redis", "Docker, AWS Lambda and ECS", "GitLab CI, pytest, code review standards"]),
              ("Python Developer, Kodano", "2016 - 2020", ["Django web apps on PostgreSQL"])],
         skills="Python, Django, FastAPI, PostgreSQL, Redis, Celery, Docker, AWS, GitLab CI, pytest, Git",
         edu="MSc Computer Science, AGH University, 2016"),
    dict(file="daniel_mensah.pdf", job="python-backend-engineer", expected="maybe",
         name="Daniel Mensah", title="Python Developer", loc="Accra, Ghana",
         summary="Python developer with 3 years building Django REST APIs for local businesses.",
         exp=[("Python Developer, Kente Digital (agency)", "2022 - now",
               ["Django REST Framework APIs for client apps", "PostgreSQL databases", "Docker for local development", "Git with GitHub"])],
         skills="Python, Django, Django REST Framework, PostgreSQL, Docker, Git",
         edu="BSc Computer Science, KNUST, 2021"),
    dict(file="sofia_rossi.txt", job="python-backend-engineer", expected="maybe",
         name="Sofia Rossi", title="Backend Developer", loc="Milan, Italy",
         summary="Backend developer, 3 years at an early-stage startup.",
         exp=[("Backend Developer, Pastaio (startup)", "2022 - now",
               ["CRUD APIs with FastAPI", "PostgreSQL with SQLAlchemy", "Docker Compose setup", "Git, small team"])],
         skills="Python, FastAPI, SQLAlchemy, PostgreSQL, Docker, Git",
         edu="Laurea in Ingegneria Informatica, 2021"),
    dict(file="kenji_watanabe.pdf", job="python-backend-engineer", expected="reject",
         name="Kenji Watanabe", title="Senior Java Engineer", loc="Osaka, Japan",
         summary="Java engineer with 7 years of Spring Boot microservices.",
         exp=[("Senior Java Engineer, Hikari Payments", "2018 - now",
               ["Spring Boot services on Oracle and PostgreSQL", "Docker and Kubernetes", "Some Python scripts for data fixes"])],
         skills="Java, Spring Boot, PostgreSQL, Oracle, Docker, Kubernetes, Git, basic Python",
         edu="BEng Information Engineering, 2017"),
    dict(file="hannah_clarke.pdf", job="python-backend-engineer", expected="reject",
         name="Hannah Clarke", title="Computer Science Graduate", loc="Leeds, UK",
         summary="Recent graduate looking for a first backend role.",
         exp=[("Final-year project", "2025 - 2026", ["Flask web app with SQLite for a university society"]),
              ("Retail assistant (part-time)", "2022 - 2025", ["Customer service"])],
         skills="Python, Flask, SQLite, HTML, Git",
         edu="BSc Computer Science, University of Leeds, 2026"),
    dict(file="marco_silva.pdf", job="python-backend-engineer", expected="reject",
         name="Marco Silva", title="Frontend Engineer", loc="Sao Paulo, Brazil",
         summary="Frontend engineer, 5 years with React and TypeScript.",
         exp=[("Frontend Engineer, Varejo Online", "2020 - now",
               ["React and Next.js storefronts", "Node.js BFF layer", "Jest and Cypress testing"])],
         skills="React, TypeScript, Next.js, Node.js, CSS, Jest, Git",
         edu="BSc Computer Science, USP, 2019"),
    dict(file="elena_petrova.pdf", job="python-backend-engineer", expected="reject",
         name="Elena Petrova", title="Data Scientist", loc="Sofia, Bulgaria",
         summary="Data scientist, 4 years of forecasting and churn models in Python.",
         exp=[("Data Scientist, TelcoBG", "2021 - now",
               ["pandas, scikit-learn and XGBoost models in Jupyter", "Dashboards in Power BI", "SQL queries on the data warehouse"])],
         skills="Python, pandas, scikit-learn, XGBoost, Jupyter, SQL, Power BI",
         edu="MSc Statistics, Sofia University, 2020"),
    dict(file="omar_haddad.pdf", job="python-backend-engineer", expected="reject",
         name="Omar Haddad", title="Backend Developer", loc="Amman, Jordan",
         summary="Backend developer, 4 years with Python and MongoDB.",
         exp=[("Backend Developer, Souq Labs", "2021 - now",
               ["FastAPI services on MongoDB", "Docker deployments", "Git, code reviews"])],
         skills="Python, FastAPI, MongoDB, Docker, Git, Redis",
         edu="BSc Software Engineering, 2020"),
    dict(file="grace_liu.pdf", job="python-backend-engineer", expected="maybe",
         name="Grace Liu", title="Full-stack Developer", loc="Vancouver, Canada",
         summary="Full-stack developer, 3 years, Django backend and Vue frontend.",
         exp=[("Full-stack Developer, Maple Clinics", "2022 - now",
               ["Django REST APIs and Vue.js front end", "PostgreSQL", "Docker for deployment to a VPS", "Git"])],
         skills="Python, Django, Django REST Framework, PostgreSQL, Docker, Vue.js, JavaScript, Git",
         edu="BSc Computer Science, UBC, 2021"),
    # ---------- recruitment-coordinator ----------
    dict(file="chloe_bennett.pdf", job="recruitment-coordinator", expected="shortlist",
         name="Chloe Bennett", title="Recruitment Coordinator", loc="Manchester, UK",
         summary="Agency recruitment coordinator with 2 years supporting 6 consultants.",
         exp=[("Recruitment Coordinator, Northstar Talent (agency)", "2024 - now",
               ["Schedules 60+ interviews a week across UK, US and India", "Keeps Bullhorn ATS records current",
                "Sources candidates on LinkedIn Recruiter", "UK right-to-work checks"])],
         skills="Bullhorn, LinkedIn Recruiter, Google Workspace, interview scheduling, right-to-work checks",
         edu="BA English Language, University of Manchester, 2023"),
    dict(file="ahmed_raza.pdf", job="recruitment-coordinator", expected="maybe",
         name="Ahmed Raza", title="HR Assistant", loc="Lahore, Pakistan (remote, UK hours)",
         summary="HR assistant with 1 year of in-house hiring support.",
         exp=[("HR Assistant, Indus Textiles", "2025 - now",
               ["Scheduled interviews for in-house roles", "Maintained candidate records in Workable", "Wrote job adverts"])],
         skills="Workable, Microsoft 365, interview scheduling, written English",
         edu="BBA, University of the Punjab, 2024"),
    dict(file="ryan_doyle.pdf", job="recruitment-coordinator", expected="reject",
         name="Ryan Doyle", title="Warehouse Supervisor", loc="Dublin, Ireland",
         summary="Warehouse supervisor managing shift rotas.",
         exp=[("Warehouse Supervisor, FastFreight", "2019 - now", ["Managed shift rotas for 30 staff", "Inventory systems"])],
         skills="Rota planning, inventory, forklift licence",
         edu="Leaving Certificate"),
]


def _lines(cv: dict) -> list[str]:
    out = [cv["name"], f"{cv['title']} | {cv['loc']} | {cv['file'].split('.')[0]}@example.com", "",
           "SUMMARY", cv["summary"], "", "EXPERIENCE"]
    for role, dates, bullets in cv["exp"]:
        out.append(f"{role} ({dates})")
        out += [f"- {b}" for b in bullets]
        out.append("")
    out += ["SKILLS", cv["skills"], "", "EDUCATION", cv["edu"], "",
            "(Synthetic CV generated for testing. This person is fictional.)"]
    return out


def write_pdf(cv, path):
    pdf = FPDF()
    pdf.add_page()
    lines = _lines(cv)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, lines[0], new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, lines[1], new_x="LMARGIN", new_y="NEXT")
    for line in lines[2:]:
        if line.isupper():
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
        else:
            pdf.multi_cell(0, 5.5, line, new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(path))


def write_docx(cv, path):
    doc = Document()
    lines = _lines(cv)
    doc.add_heading(lines[0], 0)
    for line in lines[1:]:
        if line.isupper():
            doc.add_heading(line.title(), 1)
        elif line:
            doc.add_paragraph(line)
    doc.save(path)


def main():
    OUT.mkdir(exist_ok=True)
    for cv in CVS:
        p = OUT / cv["file"]
        if p.suffix == ".pdf":
            write_pdf(cv, p)
        elif p.suffix == ".docx":
            write_docx(cv, p)
        else:
            p.write_text("\n".join(_lines(cv)), encoding="utf-8")
    with open(OUT.parent / "labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "job_id", "expected", "name"])
        for cv in CVS:
            w.writerow([cv["file"], cv["job"], cv["expected"], cv["name"]])
    print(f"Wrote {len(CVS)} synthetic CVs to {OUT}")


if __name__ == "__main__":
    main()
