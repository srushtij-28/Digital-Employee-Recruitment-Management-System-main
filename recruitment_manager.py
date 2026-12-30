import csv
from datetime import datetime
from pathlib import Path

from services.storage import load_data, save_data, next_id


class RecruitmentManager:

    APPLICATION_STATUSES = [
        "Applied",
        "Shortlisted",
        "Interview Scheduled",
        "Selected",
        "Rejected",
        "Hired"
    ]

    INTERVIEW_RESULTS = [
        "Pending",
        "Passed",
        "Failed"
    ]

    def __init__(self):
        self.candidates = load_data("candidates")
        self.jobs = load_data("jobs")
        self.applications = load_data("applications")

    def save_all(self):
        save_data("candidates", self.candidates)
        save_data("jobs", self.jobs)
        save_data("applications", self.applications)

    @staticmethod
    def validate_date(value):
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must use YYYY-MM-DD format.")

    @staticmethod
    def validate_email(email):
        email = email.strip().lower()

        if "@" not in email:
            raise ValueError("Invalid email address.")

        local, separator, domain = email.partition("@")

        if not local or not separator or "." not in domain:
            raise ValueError("Invalid email address.")

        return email

    def get_candidate(self, candidate_id):
        return next(
            (c for c in self.candidates if c["id"] == candidate_id),
            None
        )

    def get_job(self, job_id):
        return next(
            (j for j in self.jobs if j["id"] == job_id),
            None
        )

    def get_application(self, application_id):
        return next(
            (
                a for a in self.applications
                if a["id"] == application_id
            ),
            None
        )

    def add_candidate(self, name, email, phone, qualification, skills):
        name = name.strip()
        phone = phone.strip()
        qualification = qualification.strip()

        if not name or not qualification:
            raise ValueError("Name and qualification are required.")

        email = self.validate_email(email)

        if any(c["email"] == email for c in self.candidates):
            raise ValueError("Candidate email already exists.")

        skill_list = [
            skill.strip()
            for skill in skills.split(",")
            if skill.strip()
        ]

        if not skill_list:
            raise ValueError("Enter at least one skill.")

        candidate = {
            "id": next_id(self.candidates),
            "name": name,
            "email": email,
            "phone": phone,
            "qualification": qualification,
            "skills": skill_list,
            "created_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        self.candidates.append(candidate)
        self.save_all()

        return candidate

    def add_job(self, title, department, description,
                required_skills, vacancies):

        title = title.strip()
        department = department.strip()
        description = description.strip()

        if not title or not department or not description:
            raise ValueError("Job details cannot be empty.")

        try:
            vacancies = int(vacancies)
        except ValueError:
            raise ValueError("Vacancies must be a number.")

        if vacancies <= 0:
            raise ValueError("Vacancies must be greater than zero.")

        skills = [
            skill.strip()
            for skill in required_skills.split(",")
            if skill.strip()
        ]

        if not skills:
            raise ValueError("Enter at least one required skill.")

        job = {
            "id": next_id(self.jobs),
            "title": title,
            "department": department,
            "description": description,
            "required_skills": skills,
            "vacancies": vacancies,
            "active": True,
            "created_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        self.jobs.append(job)
        self.save_all()

        return job

    def list_candidates(self):
        return self.candidates

    def list_jobs(self, active_only=False):
        if active_only:
            return [job for job in self.jobs if job["active"]]

        return self.jobs

    def apply_for_job(self, candidate_id, job_id):
        candidate = self.get_candidate(candidate_id)
        job = self.get_job(job_id)

        if not candidate:
            raise ValueError("Candidate not found.")

        if not job:
            raise ValueError("Job not found.")

        if not job["active"]:
            raise ValueError("This job opening is inactive.")

        duplicate = any(
            application["candidate_id"] == candidate_id
            and application["job_id"] == job_id
            for application in self.applications
        )

        if duplicate:
            raise ValueError("Candidate already applied for this job.")

        application = {
            "id": next_id(self.applications),
            "candidate_id": candidate_id,
            "job_id": job_id,
            "status": "Applied",
            "interview_date": None,
            "interview_result": "Pending",
            "notes": "",
            "applied_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        self.applications.append(application)
        self.save_all()

        return application

    def update_status(self, application_id, status):
        application = self.get_application(application_id)

        if not application:
            raise ValueError("Application not found.")

        if status not in self.APPLICATION_STATUSES:
            raise ValueError("Invalid application status.")

        if application["status"] in ["Hired", "Rejected"]:
            raise ValueError(
                "A hired or rejected application cannot be changed."
            )

        if status == "Hired":
            if application["status"] != "Selected":
                raise ValueError(
                    "Only selected candidates can be marked as hired."
                )

        if status == "Selected":
            if application["interview_result"] != "Passed":
                raise ValueError(
                    "Candidate must pass an interview before selection."
                )

        if status == "Interview Scheduled":
            if not application["interview_date"]:
                raise ValueError(
                    "Schedule an interview before updating this status."
                )

        application["status"] = status
        self.save_all()

        return application

    def schedule_interview(self, application_id, interview_date):
        application = self.get_application(application_id)

        if not application:
            raise ValueError("Application not found.")

        if application["status"] in ["Hired", "Rejected"]:
            raise ValueError(
                "Cannot schedule an interview for this application."
            )

        interview = self.validate_date(interview_date)
        today = datetime.now().date()

        if interview.date() < today:
            raise ValueError("Interview date cannot be in the past.")

        application["interview_date"] = interview_date
        application["interview_result"] = "Pending"
        application["status"] = "Interview Scheduled"

        self.save_all()

        return application

    def record_interview_result(self, application_id, result, notes):
        application = self.get_application(application_id)

        if not application:
            raise ValueError("Application not found.")

        if application["status"] != "Interview Scheduled":
            raise ValueError(
                "Application does not have a scheduled interview."
            )

        if result not in self.INTERVIEW_RESULTS[1:]:
            raise ValueError("Result must be Passed or Failed.")

        application["interview_result"] = result
        application["notes"] = notes.strip()

        if result == "Failed":
            application["status"] = "Rejected"
        else:
            application["status"] = "Selected"

        self.save_all()

        return application

    def deactivate_job(self, job_id):
        job = self.get_job(job_id)

        if not job:
            raise ValueError("Job not found.")

        job["active"] = False
        self.save_all()

    def get_job_applications(self, job_id):
        if not self.get_job(job_id):
            raise ValueError("Job not found.")

        return [
            a for a in self.applications
            if a["job_id"] == job_id
        ]

    def get_candidate_applications(self, candidate_id):
        if not self.get_candidate(candidate_id):
            raise ValueError("Candidate not found.")

        return [
            a for a in self.applications
            if a["candidate_id"] == candidate_id
        ]

    def get_dashboard(self):
        summary = {
            "total_candidates": len(self.candidates),
            "total_jobs": len(self.jobs),
            "active_jobs": sum(1 for j in self.jobs if j["active"]),
            "total_applications": len(self.applications),
            "applied": 0,
            "shortlisted": 0,
            "interview_scheduled": 0,
            "selected": 0,
            "rejected": 0,
            "hired": 0
        }

        for application in self.applications:
            key = application["status"].lower().replace(" ", "_")

            if key in summary:
                summary[key] += 1

        return summary

    def export_applications(self):
        export_dir = (
            Path(__file__).resolve().parent.parent / "exports"
        )
        export_dir.mkdir(exist_ok=True)

        file_path = export_dir / "recruitment_report.csv"

        with file_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Application ID",
                "Candidate",
                "Email",
                "Job Title",
                "Department",
                "Status",
                "Interview Date",
                "Interview Result",
                "Notes",
                "Applied At"
            ])

            for application in self.applications:
                candidate = self.get_candidate(
                    application["candidate_id"]
                )
                job = self.get_job(application["job_id"])

                if not candidate or not job:
                    continue

                writer.writerow([
                    application["id"],
                    candidate["name"],
                    candidate["email"],
                    job["title"],
                    job["department"],
                    application["status"],
                    application["interview_date"] or "",
                    application["interview_result"],
                    application["notes"],
                    application["applied_at"]
                ])

        return file_path
