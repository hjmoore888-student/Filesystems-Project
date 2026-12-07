# Hospital Provider System

## Project Description

The Hospital Provider System is a web application that
allows hospital staff and providers to manage patient
information, visits, diagnoses, and recommendations.

## Intended Operating System

Windows 10 or Windows 11.

## Dependencies

- Python 3.10 or newer
- MySQL Server 8.0
- MySQL Workbench
- Flask
- MySQL Connector for Python
- Web browser

## Installation Instructions

1. Download the project files from this GitHub repository.
2. Install Python, MySQL Server, and MySQL Workbench.
3. Open MySQL Workbench and connect to the MySQL server.
4. Execute HospitalSystem.sql to create and populate
   the database.
5. Configure the MySQL connection credentials in Queries.py
   or through environment variables.
6. Run install.bat to install the required Python packages.

   Alternatively, run:

   pip install flask mysql-connector-python

7. Open a terminal in the project directory.
8. Start the application by running:

   python api.py

9. Open a web browser and navigate to:

   http://localhost:3000

10. Log in using one of the sample accounts below.

## Sample Login Credentials

| Username | Password | Role |
|----------|----------|------|
| jsmith | DEMO | Staff |
| bdavis | DEMO | Staff |
| hjames | DEMO_HASH | Provider |
| psawyer | DEMO_HASH | Provider |
| lgilmore | DEMO_HASH | Provider |

## System Deployment

The system is a self-hosted web application using Flask
and MySQL. Both the API and MySQL Server need to remain
running while the website is in use.

## Running the Terminal Application

The system can also be accessed through the terminal
by running:

python main.py
