# Data Service

Owner: Cassandra

Flask API in front of PostgreSQL. Saves defect reports, lists them, marks them
as fixed, and serves heatmap data. Called only by the API Gateway.

## Files
| File | Purpose |
|---|---|
| `app.py` | Flask API |
| `init.sql` | Creates the `blocks` and `reports` tables |
| `seed.sql` | Test HDB blocks |
| `requirements.txt` | Python libraries |
| `Dockerfile` | Builds the data service image |

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/records` | Save a report |
| GET | `/records?priority=&status=&block=` | List reports (filters optional) |
| PATCH | `/records/{id}` | Set status to `open` or `fixed` |
| GET | `/records/heatmap` | Open defects per block, with urgent count |

Full request/response formats: [../docs/API_CONTRACT.md](../docs/API_CONTRACT.md)

## Environment variables
| Variable | Default | Purpose |
|---|---|---|
| DB_HOST | localhost | PostgreSQL host |
| DB_PORT | 5432 | PostgreSQL port |
| DB_NAME | defects | Database name |
| DB_USER | defect | Database user |
| DB_PASSWORD | devpassword | Database password (dev only — Secret in Kubernetes) |
| FLASK_DEBUG | (off) | Set to `1` for debug mode |

## Run with Docker
Run from inside the `database/` folder.

```powershell
# 1. Network so the containers can find each other by name
docker network create defect-net

# 2. PostgreSQL (runs init.sql then seed.sql on first start)
docker run -d --name defect-db --network defect-net `
  -e POSTGRES_USER=defect -e POSTGRES_PASSWORD=devpassword -e POSTGRES_DB=defects `
  -v "${PWD}\init.sql:/docker-entrypoint-initdb.d/01_init.sql" `
  -v "${PWD}\seed.sql:/docker-entrypoint-initdb.d/02_seed.sql" `
  postgres:16

# 3. Data service
docker run -d --name data-svc --network defect-net `
  -e DB_HOST=defect-db -p 5002:5002 `
  cassandraviolette/defect-data-service:v1

# 4. Test
Invoke-RestMethod http://localhost:5002/health
```

Docker Hub image: `yourdockerhubname/defect-data-service:v1`

## Run locally (without Docker)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Needs PostgreSQL running on localhost:5432 (step 2 above, with `-p 5432:5432`).

## Notes
- `init.sql` only runs on an empty database. After changing it, remove the
  container with `docker rm -f -v defect-db` and start it again.
- Block data: HDB Property Information (data.gov.sg, Singapore Open Data Licence).
  Coordinates from OneMap (Singapore Land Authority). Regenerate with
  `python scripts/build_blocks_seed.py` (needs ONEMAP_EMAIL and ONEMAP_PASSWORD set).