# egt307_project
# HDB Common Area Defect Checker

EGT307 AI Applications Development — Team [team name]

An AI application that helps town council officers inspect HDB common areas.
An officer takes a phone photo of a defect, the system identifies the defect
type, ranks how urgent it is, and shows where defects are on a heatmap of blocks.

## Problem
Town council officers check HDB common areas by eye, so inspections are slow,
inconsistent, and dangerous defects like spalling concrete can be missed.

## Objectives
1. Classify a photo into 7 types: algae, major crack, minor crack, peeling,
   spalling, stain, plain (no defect)
2. Rank each defect by urgency so dangerous ones are fixed first
3. Show where open defects are on a heatmap of HDB blocks

## Architecture
| Service | Folder | Owner | Port | Purpose |
|---|---|---|---|---|
| Dashboard | `dashboard/` | Member D | 8501 | Web UI to upload photos and view results and heatmap |
| API Gateway | `gateway/` | Member C | 5000 | Routes requests, applies urgency rules |
| Inference | `inference/` | Member B | 5001 | Classifies defect photos |
| Data service | `database/` | Member A | 5002 | Saves reports, serves heatmap data |
| PostgreSQL | `database/` | Member A | 5432 | Stores reports and HDB blocks |

Request flow: Dashboard → Gateway → Inference (defect type) → Gateway (urgency) → Data service → PostgreSQL

Full endpoint details: [docs/API_CONTRACT.md](docs/API_CONTRACT.md)
Architecture diagram: TODO (docs/)

## Repository structure
```
dashboard/   Web UI
gateway/     API Gateway
inference/   AI model service
database/    Data service + PostgreSQL schema
k8s/         Kubernetes manifests
data/        Dataset info and sample images
docs/        API contract, diagrams, notes
```

## Dataset
BD3 Building Defects Detection Dataset (Kottari & Arjunan, 2024), from Kaggle.
See [data/README.md](data/README.md) for source, classes and licence.

## How to run

### Docker (each service on its own)
See the README in each service folder.

### Kubernetes (Minikube)
TODO — steps will be added once all manifests are in `k8s/`.

## Known issues and limitations
- Training photos are not from Singapore HDB blocks, so accuracy on real HDB
  photos may be lower
- Dataset licence is not stated on Kaggle; used for educational purposes only
- Some defects (rust, water seepage) are not in the dataset and cannot be detected
- One photo gives one label; the app does not draw boxes around defects
- Urgency levels are the team's own rules, not an engineering standard
- Photos are not stored, only the results
- Heatmap demo uses simulated reports

## Team
| Name | GitHub | Microservice |
|---|---|---|
| Cassandra | @CassandraViolette | Data service, PostgreSQL, Kubernetes |
| [Name] | @[username] | AI Inference |
| [Name] | @[username] | API Gateway |
| [Name] | @[username] | Dashboard |