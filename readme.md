# LinkedIn Company Page Scraping & REST API

This project provides RESTful GET APIs to fetch LinkedIn company page data from a MySQL database.
If a requested company is not found in the database, the system automatically scrapes the data
in real time using Selenium and stores it for future requests.

---

## Features

- Database-first approach (scrape only when data is missing)
- LinkedIn login and scraping using Selenium
- Company profile, employees, posts, and comments scraping
- REST APIs with filtering and pagination
- MySQL for persistent storage
- APIs tested using Postman

---

## Tech Stack

- Python
- Flask
- Selenium
- MySQL
- Postman
- dotenv

---

## Database Schema

### Tables

- `companies`
- `company_posts`
- `post_comments`
- `company_employees`

All tables are normalized and linked using foreign keys.

---

## API Endpoints
All REST API endpoints are documented and tested using Postman.

A Postman collection is included in this repository: **LinkedIn Scrape API.postman_collection.json**

