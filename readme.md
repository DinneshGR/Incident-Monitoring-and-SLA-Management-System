# Application Incident & SLA Monitoring System

An end-to-end application monitoring and incident management system that analyzes application logs, detects abnormal patterns, classifies incident severity, tracks SLA compliance, and provides operational visibility through a Streamlit dashboard.

**Built with:** Python · Pandas · PostgreSQL · FastAPI · Streamlit · Plotly · SQLAlchemy

---

## 1. Project Overview

Application environments generate large volumes of logs containing informational messages, warnings, and errors. Manually reviewing these logs makes it difficult to identify recurring failures, prioritize incidents, and monitor service-level agreements (SLAs).

This project addresses that challenge by developing an automated incident monitoring system that:

- Ingests and preprocesses application log data.
- Validates timestamps and log records.
- Identifies repeated and isolated warning patterns.
- Classifies incidents using configurable severity rules.
- Correlates detected patterns with existing incidents.
- Tracks incident lifecycle and SLA performance.
- Maintains root cause analysis (RCA) reports.
- Exposes operational information through REST APIs.
- Displays incident and SLA metrics through an interactive dashboard.

## 2. System Architecture

```text
             OpenStack Log Dataset
                       |
                       v
              Log Ingestion
                       |
                       v
            Data Preprocessing
                       |
                       v
             Data Validation
                       |
                       v
             PostgreSQL Database
                       |
                       v
          Incident Detection Engine
                       |
              +--------+--------+
              |                 |
              v                 v
       Pattern Detection   Severity Classification
              |                 |
              +--------+--------+
                       |
                       v
             Incident Correlation
                       |
                       v
              Incident Management
                       |
             +---------+----------+
             |                    |
             v                    v
        SLA Monitoring       RCA Management
             |                    |
             +---------+----------+
                       |
                       v
                 FastAPI
                       |
                       v
              Streamlit Dashboard
                       |
                       v
             Operational Reporting
```

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Database | PostgreSQL |
| Database Integration | SQLAlchemy |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data Format | CSV |
| API Testing | PowerShell, FastAPI Swagger UI |
| Dataset | OpenStack Logs – LogHub |

## 4. Dataset

The project uses the OpenStack log dataset from LogHub.

**Dataset source:**
- [LogHub – OpenStack](https://github.com/logpai/loghub/tree/master/OpenStack)
- [OpenStack Dataset Download](https://zenodo.org/records/8196385)

### Dataset Statistics

| Metric | Value |
|---|---:|
| Total log records | 2,000 |
| INFO records | 1,969 |
| WARNING records | 31 |
| ERROR records | 0 |
| Duplicate records removed | 0 |
| Valid records | 2,000 |
| Records requiring review | 0 |
| Validation rate | 100% |

### Log Processing

The preprocessing pipeline performs:

- CSV/log parsing.
- Column normalization.
- Timestamp conversion.
- Missing-value inspection.
- Duplicate detection.
- Data validation.
- Processed dataset generation.

Processed data is stored in:

```text
data/processed/openstack_processed.csv
```

## 5. Incident Detection Engine

The incident detection engine identifies application issues using event patterns and configurable rules.

### Pattern Detection

Two detection approaches are implemented.

**A. Repeated warning detection**

Identifies warning events occurring at least five times within a five-minute window.

Example:

```text
Component: nova.virt.libvirt.imagecache
Event ID: E42
Pattern: Unknown base file
Occurrences: 30
Detection Type: REPEATED_WARNING
Severity: P2
```

**B. Isolated warning detection**

Identifies selected warning patterns that can qualify as individual incident candidates.

Example:

```text
Component: nova.compute.manager
Event ID: E43
Pattern: Instance power-state mismatch
Occurrences: 1
Detection Type: ISOLATED_WARNING
Severity: P3
```

### Severity Classification

The severity classifier uses configurable rules.

| Severity | Description |
|---|---|
| P1 | Critical application failure |
| P2 | High-priority repeated failure |
| P3 | Moderate or isolated issue |
| P4 | Low-priority issue |

Example detection rules:

- Critical application failure keywords → P1.
- Repeated errors → P2.
- Repeated unknown base-file warnings → P2.
- Selected isolated instance power-state warnings → P3.
- Other repeated warnings → P3.

These are project-defined demonstration rules, not official OpenStack severity classifications.

### Incident Correlation

Before creating a new incident, the system checks whether a detected pattern matches an existing incident.

This helps prevent duplicate incident creation.

Existing incident records are preserved when a severity mismatch is detected; automatic historical severity modification is not performed.

## 6. Incident Lifecycle Management

The incident lifecycle supports the following transitions:

```text
OPEN
  |
  v
ACKNOWLEDGED
  |
  v
RESOLVED
  |
  v
CLOSED
```

Incident information includes:

- Incident number.
- Application ID.
- Source log ID.
- Incident title.
- Description.
- Severity.
- Status.
- Creation timestamp.
- Acknowledgement timestamp.
- Resolution timestamp.
- Closure timestamp.

## 7. SLA Monitoring

The SLA engine monitors response and resolution targets according to incident severity.

### SLA Features

- Severity-based SLA policies.
- Response deadline calculation.
- Resolution deadline calculation.
- Response breach detection.
- Resolution breach detection.
- Escalation tracking.
- SLA compliance calculation.
- Breach reporting.

### Example SLA Policy Structure

| Severity | Response Target | Resolution Target |
|---|---:|---:|
| P1 | Configured in database | Configured in database |
| P2 | 15 minutes | 240 minutes |
| P3 | 60 minutes | 480 minutes |
| P4 | 240 minutes | 1,440 minutes |

The P2, P3, and P4 values reflect the configured project policies.

## 8. Root Cause Analysis (RCA)

The RCA module maintains investigation and resolution documentation.

It supports:

- Root cause identification.
- Investigation notes.
- Corrective actions.
- Preventive actions.
- Resolution summaries.
- Investigator details.
- Incident-to-RCA association.

RCA reports are linked to existing incident records.

## 9. Database Design

The project uses PostgreSQL for persistent storage.

### Main Tables

| Table | Purpose |
|---|---|
| applications | Application information |
| application_logs | Processed application log records |
| incidents | Incident records and lifecycle |
| incident_events | Incident activity history |
| sla_policies | Severity-based SLA configurations |
| incident_sla | SLA deadlines, breaches, and escalations |
| root_cause_reports | RCA documentation |

### Verified Database Snapshot

| Table | Current Records |
|---|---:|
| applications | 10 |
| application_logs | 2,000 |
| incidents | 1 |
| incident_events | 7 |
| incident_sla | 1 |
| root_cause_reports | 1 |

These figures represent a verified development snapshot and may change as new incidents are created.

## 10. FastAPI Endpoints

FastAPI exposes REST endpoints for incident and SLA operations.

### Health Check

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | API health status |
| GET | `/` | API root |

### Incident Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/incidents` | Retrieve incidents |
| GET | `/incidents/{incident_id}` | Retrieve incident details |
| POST | `/incidents/{incident_number}/acknowledge` | Acknowledge incident |
| POST | `/incidents/{incident_number}/resolve` | Resolve incident |
| POST | `/incidents/{incident_number}/close` | Close incident |

### SLA and RCA

| Method | Endpoint | Description |
|---|---|---|
| GET | `/sla` | Retrieve SLA records |
| GET | `/rca` | Retrieve RCA reports |
| GET | `/sla/metrics` | SLA performance metrics |
| GET | `/sla/compliance` | SLA compliance percentages |
| GET | `/sla/breaches` | Retrieve SLA breach records |

### Reporting

| Method | Endpoint | Description |
|---|---|---|
| GET | `/reports/summary` | Incident summary and severity counts |

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 11. Streamlit Dashboard

The dashboard provides operational visibility into incident and SLA performance.

### Dashboard Components

- Total incidents.
- Open incidents.
- Resolved incidents.
- Closed incidents.
- Response SLA breaches.
- Resolution SLA breaches.
- Incident severity distribution.
- Incident records.
- Severity and status filters.
- SLA monitoring records.
- Root cause analysis reports.

Dashboard execution:

```powershell
python -m streamlit run dashboard/app.py
```

Default dashboard address:

```text
http://localhost:8501
```

## 12. Project Structure

```text
application-incident-monitor/
│
├── api/
│   ├── main.py
│   └── routes.py
│
├── alerts/
│
├── dashboard/
│   ├── __init__.py
│   ├── app.py
│   └── dashboard_queries.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
│
├── database/
│   ├── connection.py
│   ├── check_database.py
│   ├── inspect_schema.py
│   └── migrate_sla_schema.py
│
├── incident_engine/
│   ├── pattern_detector.py
│   ├── severity_classifier.py
│   ├── incident_correlator.py
│   ├── incident_creator.py
│   └── incident_lifecycle.py
│
├── ingestion/
│   └── preprocess.py
│
├── investigation/
│   └── rca_manager.py
│
├── scripts/
│   ├── analyze_warning_patterns.py
│   ├── run_incident_detection.py
│   ├── create_incidents.py
│   ├── create_rca_report.py
│   ├── manage_incident.py
│   └── check_database_counts.py
│
├── sla_engine/
│
├── tests/
│
├── config/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

*Note: The directory tree is a project layout reference. Adjust individual filenames to match the files present in your local repository.*

## 13. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- PostgreSQL.
- Git.
- PowerShell or terminal.

### Step 1 – Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/application-incident-monitor.git

cd application-incident-monitor
```

Replace `YOUR_USERNAME` with your GitHub username and use your actual repository name.

### Step 2 – Create a virtual environment

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

### Step 3 – Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 4 – Configure environment variables

Create a `.env` file using `.env.example`.

Configure the PostgreSQL connection string according to your local database.

Example:

```env
DATABASE_URL=postgresql+psycopg2://username:password@localhost:5432/incident_monitor
```

Do not commit `.env` or database passwords to GitHub.

### Step 5 – Verify database connection

```powershell
python -m database.check_database
```

### Step 6 – Preprocess the dataset

```powershell
python -m ingestion.preprocess
```

### Step 7 – Analyze warning patterns

```powershell
python -m scripts.analyze_warning_patterns
```

### Step 8 – Run incident detection in dry-run mode

```powershell
python -m scripts.run_incident_detection
```

The dry-run mode does not modify database records.

### Step 9 – Start FastAPI

```powershell
python -m uvicorn api.main:app --reload
```

### Step 10 – Start Streamlit

Open a second terminal:

```powershell
python -m streamlit run dashboard/app.py
```

## 14. Testing and Verification

The project includes verification scripts and API checks.

### Database verification

```powershell
python -m scripts.check_database_counts
```

### Pattern detection

```powershell
python -m incident_engine.pattern_detector
```

### Incident detection

```powershell
python -m scripts.run_incident_detection
```

### API verification

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health

Invoke-RestMethod http://127.0.0.1:8000/reports/summary

Invoke-RestMethod http://127.0.0.1:8000/sla/metrics

Invoke-RestMethod http://127.0.0.1:8000/sla/compliance

Invoke-RestMethod http://127.0.0.1:8000/sla/breaches
```

## 15. Verified Project Results

The current development version has demonstrated:

- 2,000 OpenStack log records processed.
- 100% dataset validation rate.
- 31 warning records identified.
- 30 repeated unknown base-file warnings detected.
- 1 isolated instance power-state warning detected.
- 2 independent warning patterns identified.
- Severity classification for P2 and P3 candidates.
- Existing incident correlation and duplicate prevention.
- PostgreSQL persistence for application logs, incidents, SLA records, and RCA reports.
- FastAPI incident, reporting, and SLA endpoints responding successfully.
- Streamlit dashboard displaying incident and SLA information.

**Important:** The two detected patterns are not yet two persisted incidents. The E42 pattern currently correlates with an existing incident, while E43 remains a new incident candidate in dry-run mode.

## 16. Future Enhancements

- Support for multiple application log datasets.
- Real-time log ingestion.
- Advanced event correlation and incident deduplication.
- Configurable detection rules and severity policies.
- Automated incident creation and escalation.
- Email and notification integrations.
- Advanced anomaly detection using machine learning.
- Root cause recommendation using NLP.
- Docker-based deployment.
- Role-based access control.
- Automated unit and integration testing.
- Historical incident trend analysis.

## 17. Key Skills Demonstrated

**Programming and Data Engineering**
- Python
- Pandas
- Data preprocessing
- Data validation
- Event pattern analysis

**Backend and Database**
- FastAPI
- REST API development
- PostgreSQL
- SQL
- SQLAlchemy
- Database schema design

**Monitoring and Incident Management**
- Incident detection
- Severity classification
- Incident correlation
- SLA monitoring
- Escalation tracking
- Root cause analysis

**Visualization**
- Streamlit
- Plotly
- Operational dashboards
- KPI reporting

---

## Author

**Dinnesh G R**

- LinkedIn: [linkedin.com/in/gr-dinnesh](https://linkedin.com/in/gr-dinnesh)
- GitHub: [github.com/DinneshGR](https://github.com/DinneshGR)
- Portfolio: [dinneshgr.netlify.app](https://dinneshgr.netlify.app)

---

*This project was developed as a practical application monitoring and incident management system using an OpenStack log dataset.*