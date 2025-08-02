# Credit Approval System

This is a backend internship project using Django, PostgreSQL, and Docker.

## Running the project ##

Credit Approval System
Author: Yuvika Chaudhary
Email: yuvika975@gmail.com
GitHub: Yuvikaa106/credit-approval-system

Project Overview
This backend platform is designed for managing customer credit evaluations, eligibility checks, loan approval/decline, and bulk data imports. It’s built using Django REST Framework, PostgreSQL, Redis, Celery, and Docker. The project was developed using VS Code.

## Features ##
Customer registration with automatic approved credit limit calculation.

Detailed credit and loan eligibility checks, with scoring and interest corrections.

Loan creation respecting all business approval logic, debt tracking, and EMI calculations.

APIs to view individual loans and all customer loans, including repayments left.

Bulk import from Excel using Celery background tasks.

Fully dockerized system—runs all services via Docker Compose.

## Requirements ##
Docker & Docker Compose

 VS Code for development

Excel files: customer_data.xlsx, loan_data.xlsx (place these in a DATA folder at project root)



text
git clone https://github.com/Yuvikaa106/credit-approval-system.git
cd credit-approval-system
Add Data Files

customer_data.xlsx and loan_data.xlsx into a new folder named DATA at the root of this project

Build and run project

text
docker-compose up --build -d
Start the Celery worker (optional, recommended for data import)

text
docker-compose exec celery celery -A app.core worker --loglevel=info
Import Excel data (optional) 

text
docker-compose exec web python app/manage.py import_data /code/DATA/customer_data.xlsx /code/DATA/loan_data.xlsx
APIs will be available at:
http://localhost:8000/api/

## API Endpoints ##
Method	       Endpoint	                      Description
POST	/api/register/	               Register a new customer
POST    /api/check-eligibility/	       Check customer’s loan eligibility
POST   /api/create-loan/	           Create a loan for a customer
GET	   /api/view-loan/<loan_id>/       View details for a specific loan
GET	   /api/view-loans/<customer_id>/  List all loans for a customer

## Example API Requests ##
POST /api/register/

json
{
  "first_name": "Alice",
  "last_name": "Smith",
  "age": 30,
  "phone_number": "9876543210",
  "monthly_income": "40000.00"
}
POST /api/check-eligibility/

json
{
  "customer_id": 1,
  "loan_amount": "120000.00",
  "interest_rate": "11.00",
  "tenure": 12
}
POST /api/create-loan/

json
{
  "customer_id": 1,
  "loan_amount": "120000.00",
  "interest_rate": "11.00",
  "tenure": 12,
  "start_date": "2025-08-03",
  "end_date": "2026-08-03"
}
GET /api/view-loan/1/
No request body needed.

GET /api/view-loans/1/
No request body needed.


## Troubleshooting ##
Use docker-compose ps to make sure all containers are running.

View logs for any errors:

text
docker-compose logs web --tail=50
docker-compose logs celery --tail=50
Restart services if you make code changes:

text
docker-compose restart web
Use Postman or curl to test POST endpoints; browsers can only use GET by default.

Excel import files must be within /code/DATA/ in the Docker container.

Maintainer
Yuvika Chaudhary
📧 yuvika975@gmail.com

Thanks for reviewing this project!