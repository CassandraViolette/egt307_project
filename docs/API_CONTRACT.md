# API Contract

## Services and ports
| Service      | Owner       | Port | K8s Service name |
|--------------|-------------|------|------------------|
| Dashboard    | Member D    | 8501 | dashboard-svc (NodePort) |
| API Gateway  | Member C    | 5000 | gateway-svc |
| Inference    | Member B    | 5001 | inference-svc |
| Data service | Team Leader | 5002 | data-svc |
| PostgreSQL   | Team Leader | 5432 | postgres-svc |

Every service has `GET /health` → `{"status": "ok"}`.
Errors always return `{"error": "message"}` with status 400, 404 or 500.

## Defect classes
algae, major_crack, minor_crack, peeling, plain, spalling, stain
(plain = wall with no defect)

## Urgency rules (applied by the Gateway)
| Urgency      | Classes |
|--------------|---------|
| urgent       | spalling, major_crack |
| schedule     | minor_crack, peeling |
| cosmetic     | algae, stain |
| none         | plain |
| needs_review | any class with confidence below 0.6 |

---

## 1. API Gateway (used by the Dashboard)

### POST /api/reports
Upload a photo for checking.
Request (multipart/form-data): `image` (file), `block`, `street`, `location_note`
Response 201:
```json
{"id": 12, "defect_type": "spalling", "confidence": 0.91,
 "priority": "urgent", "status": "open", "created_at": "2027-01-20T10:15:00"}
```

### GET /api/reports?priority=&status=&block=
List reports (all filters optional). Response 200: list of report objects.

### PATCH /api/reports/{id}
Request: `{"status": "fixed"}` → Response 200: updated report

### GET /api/heatmap
Response 200:
```json
[{"block": "528", "street": "JURONG WEST ST 52", "lat": 1.349, "lon": 103.718,
  "total": 5, "urgent": 2}]
```

---

## 2. Inference (internal, called by Gateway)

### POST /predict
Request (multipart/form-data): `image` (file)
Response 200:
```json
{"defect_type": "spalling", "confidence": 0.91,
 "scores": {"algae": 0.01, "major_crack": 0.03, "minor_crack": 0.01,
            "peeling": 0.02, "plain": 0.01, "spalling": 0.91, "stain": 0.01}}
```

---

## 3. Data service (internal, called by Gateway)

### GET /blocks?town=
List HDB blocks (town filter optional). Used by the Dashboard for block selection.
Response 200: `[{"block": "528", "street": "JURONG WEST ST 52", "town": "Jurong West", "year_completed": 1984, "lat": 1.35, "lon": 103.72}]`

### POST /records
Request (JSON): `block, street, location_note, defect_type, confidence, priority`
Response 201: saved record (with id, status "open", created_at, lat, lon)

### GET /records?priority=&status=&block=
### PATCH /records/{id}  → `{"status": "fixed"}`
### GET /records/heatmap → same format as Gateway's /api/heatmap