# JobPilot AI

An AI-assisted job discovery and application-tracking project built to help streamline the job search workflow.

## Overview

JobPilot AI is a software project developed with a Python backend. The project work includes building backend APIs and integrating job-discovery automation components.

## Technology Stack

- Python
- FastAPI
- MySQL
- Alembic for database migrations
- REST APIs

## Job Discovery Workflow

The planned automation workflow connects:

1. **Scheduler** – n8n triggers a recurring job search workflow.
2. **Job data collection** – Apify LinkedIn Jobs Scraper collects matching job listings.
3. **Storage and tracking** – job details can be recorded in Google Sheets or MySQL for review and tracking.
4. **Notifications** – matching opportunities can be surfaced through Telegram or email alerts.

## Backend Development

The backend is built with FastAPI and uses MySQL for persistent data storage. Alembic is used to manage database schema migrations.

## Local Setup

The exact environment variables and run commands depend on the current backend configuration. Start by cloning the repository and reviewing the backend configuration and dependency files:

```bash
git clone https://github.com/pragin6132/JobPilot-AI.git
cd JobPilot-AI
```

Then install the dependencies listed in the repository and configure the required local environment variables. Do not commit secrets or API keys.

## Project Status

This repository is an ongoing project. Refer to the source code and configuration files for the currently implemented modules and integrations.

## Author

**Pragin Barath**  
[GitHub](https://github.com/pragin6132)
