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
- **Defect images:** BD3 Building Defects Detection Dataset (Kottari & Arjunan, 2024),
  from Kaggle. See [data/README.md](data/README.md) for source, classes and licence.
- **HDB blocks:** 302 residential blocks in Ang Mo Kio, Jurong West and Tampines,
  from HDB Property Information (data.gov.sg). Coordinates from OneMap (SLA).

## How to run

### Docker (each service on its own)
See the README in each service folder.

### Kubernetes (Minikube)

**Requirements:** Docker Desktop, Minikube, kubectl

```powershell
# 1. Start the cluster
minikube start --driver=docker

# 2. Deploy everything (run from the repo root)
kubectl apply -f k8s/

# 3. Wait until all pods show Running and 1/1
kubectl get pods -w

# 4. Open a tunnel to the data service (keep this terminal open)
kubectl port-forward svc/data-svc 5002:5002

# 5. Test (in a second terminal)
Invoke-RestMethod http://localhost:5002/health
```

**What's in `k8s/`:**
| File | Kind | Purpose |
|---|---|---|
| `db-secret.yaml` | Secret | Database password |
| `db-config.yaml` | ConfigMap | Database host, port, name, user |
| `db-init.yaml` | ConfigMap | Table schema and HDB block data (from `database/*.sql`) |
| `postgres-pvc.yaml` | PersistentVolumeClaim | Keeps database data when the pod restarts |
| `postgres.yaml` | Deployment + Service | PostgreSQL (1 replica, `postgres-svc`) |
| `data-service.yaml` | Deployment + Service | Data service (2 replicas, `data-svc`, health probes) |

TODO: gateway, inference and dashboard manifests.

**Scaling:**
```powershell
kubectl scale deployment data-service --replicas=4
```

**Reset the database** (needed after changing `init.sql` or `seed.sql`):
```powershell
kubectl create configmap db-init --from-file=01_init.sql=database/init.sql --from-file=02_seed.sql=database/seed.sql --dry-run=client -o yaml > k8s/db-init.yaml
kubectl delete -f k8s/postgres.yaml
kubectl delete pvc postgres-pvc
kubectl apply -f k8s/
```

**Stop:** `minikube stop` (data is kept) · **Remove everything:** `kubectl delete -f k8s/`

**Scalability and fault tolerance:**
- The data service runs 2 replicas behind one Service. If one pod fails, the
  other keeps serving and Kubernetes replaces the failed pod automatically.
- Readiness and liveness probes on `/health` stop traffic to unready pods and
  restart frozen ones.
- PostgreSQL stores data on a PersistentVolumeClaim, so data survives pod restarts.
- Settings and passwords live in a ConfigMap and Secret, not in code.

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