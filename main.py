from services.storage import initialize_storage
from services.recruitment_manager import RecruitmentManager


def show_menu():
    print("\n========== EMPLOYEE RECRUITMENT SYSTEM ==========")
    print("1. Register Candidate")
    print("2. View Candidates")
    print("3. Create Job Opening")
    print("4. View Job Openings")
    print("5. Apply for Job")
    print("6. View Job Applications")
    print("7. Schedule Interview")
    print("8. Record Interview Result")
    print("9. Update Application Status")
    print("10. View Candidate Application History")
    print("11. Recruitment Dashboard")
    print("12. Deactivate Job")
    print("13. Export Recruitment Report")
    print("0. Exit")
    print("=================================================")


def display_candidates(manager):
    candidates = manager.list_candidates()

    if not candidates:
        print("No candidates found.")
        return

    print("\nCANDIDATE LIST")

    for candidate in candidates:
        print(
            f"ID: {candidate['id']} | "
            f"Name: {candidate['name']} | "
            f"Email: {candidate['email']} | "
            f"Qualification: {candidate['qualification']} | "
            f"Skills: {', '.join(candidate['skills'])}"
        )


def display_jobs(manager):
    jobs = manager.list_jobs()

    if not jobs:
        print("No job openings found.")
        return

    print("\nJOB OPENINGS")

    for job in jobs:
        status = "Active" if job["active"] else "Inactive"

        print(
            f"ID: {job['id']} | "
            f"Title: {job['title']} | "
            f"Department: {job['department']} | "
            f"Vacancies: {job['vacancies']} | "
            f"Status: {status}"
        )


def display_applications(manager, applications):
    if not applications:
        print("No applications found.")
        return

    print("\nAPPLICATION LIST")

    for application in applications:
        candidate = manager.get_candidate(
            application["candidate_id"]
        )
        job = manager.get_job(application["job_id"])

        if not candidate or not job:
            continue

        print(
            f"ID: {application['id']} | "
            f"Candidate: {candidate['name']} | "
            f"Job: {job['title']} | "
            f"Status: {application['status']} | "
            f"Interview: {application['interview_date'] or 'Not scheduled'}"
        )


def main():
    initialize_storage()
    manager = RecruitmentManager()

    while True:
        show_menu()
        choice = input("Enter choice: ").strip()

        try:

            if choice == "1":
                name = input("Candidate name: ")
                email = input("Email: ")
                phone = input("Phone: ")
                qualification = input("Qualification: ")
                skills = input("Skills (comma separated): ")

                candidate = manager.add_candidate(
                    name,
                    email,
                    phone,
                    qualification,
                    skills
                )

                print(
                    f"Candidate registered successfully. "
                    f"ID: {candidate['id']}"
                )

            elif choice == "2":
                display_candidates(manager)

            elif choice == "3":
                title = input("Job title: ")
                department = input("Department: ")
                description = input("Job description: ")
                skills = input("Required skills (comma separated): ")
                vacancies = input("Number of vacancies: ")

                job = manager.add_job(
                    title,
                    department,
                    description,
                    skills,
                    vacancies
                )

                print(
                    f"Job created successfully. ID: {job['id']}"
                )

            elif choice == "4":
                display_jobs(manager)

            elif choice == "5":
                display_candidates(manager)
                display_jobs(manager)

                candidate_id = int(input("Candidate ID: "))
                job_id = int(input("Job ID: "))

                application = manager.apply_for_job(
                    candidate_id, job_id
                )

                print(
                    f"Application submitted successfully. "
                    f"ID: {application['id']}"
                )

            elif choice == "6":
                display_jobs(manager)

                job_id = int(input("Job ID: "))

                applications = manager.get_job_applications(job_id)
                display_applications(manager, applications)

            elif choice == "7":
                display_applications(
                    manager, manager.applications
                )

                application_id = int(
                    input("Application ID: ")
                )

                interview_date = input(
                    "Interview date (YYYY-MM-DD): "
                )

                manager.schedule_interview(
                    application_id, interview_date
                )

                print("Interview scheduled successfully.")

            elif choice == "8":
                display_applications(
                    manager, manager.applications
                )

                application_id = int(
                    input("Application ID: ")
                )

                print("1. Passed")
                print("2. Failed")

                result_choice = input("Select result: ").strip()

                results = {
                    "1": "Passed",
                    "2": "Failed"
                }

                if result_choice not in results:
                    raise ValueError("Invalid result selection.")

                notes = input("Interview notes: ")

                manager.record_interview_result(
                    application_id,
                    results[result_choice],
                    notes
                )

                print("Interview result saved successfully.")

            elif choice == "9":
                display_applications(
                    manager, manager.applications
                )

                application_id = int(
                    input("Application ID: ")
                )

                print("\nAvailable statuses:")
                for status in manager.APPLICATION_STATUSES:
                    print("-", status)

                status = input("Enter new status: ").strip()

                manager.update_status(
                    application_id, status
                )

                print("Application status updated successfully.")

            elif choice == "10":
                display_candidates(manager)

                candidate_id = int(
                    input("Candidate ID: ")
                )

                applications = manager.get_candidate_applications(
                    candidate_id
                )

                display_applications(manager, applications)

            elif choice == "11":
                summary = manager.get_dashboard()

                print("\n========== RECRUITMENT DASHBOARD ==========")

                for key, value in summary.items():
                    print(
                        f"{key.replace('_', ' ').title()}: {value}"
                    )

            elif choice == "12":
                display_jobs(manager)

                job_id = int(input("Job ID: "))

                manager.deactivate_job(job_id)

                print("Job deactivated successfully.")

            elif choice == "13":
                file_path = manager.export_applications()
                print(f"Report exported: {file_path}")

            elif choice == "0":
                print("Thank you for using Recruitment Management System.")
                break

            else:
                print("Invalid choice.")

        except (ValueError, KeyError, TypeError) as error:
            print(f"Error: {error}")

        except OSError as error:
            print(f"File operation error: {error}")


if __name__ == "__main__":
    main()
