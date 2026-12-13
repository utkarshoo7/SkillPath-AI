# SkillPath AI — implementation design

## Architecture

```mermaid
flowchart TD
  A[User enters goal, skills, level, time and preference] --> B[React on Vercel]
  B --> C[FastAPI on Railway]
  C --> D[LangGraph intake / parse]
  D --> E{Versioned graph cached?}
  E -->|Yes| F[Retrieve generic graph]
  E -->|No| G[GPT API generates topics and prerequisites]
  G --> H[Pydantic + NetworkX validation]
  H --> I[(Generic graph cache)]
  F --> J[Gap classification]
  H --> J
  J --> K[Priority and topological schedule]
  K --> L[Curated resource mapping and explanations]
  L --> M[(Private roadmap and progress)]
  M --> N[Hierarchical roadmap and interactive dependency graph]
  N --> O[Concept completion and learning activity]
  O --> P[Unlock rules / delayed progress suggestions]
  P --> M
```

The main live workflow uses LangGraph's `StateGraph` with parse, graph, match and plan nodes. The offline demo calls the same deterministic nodes sequentially if LangGraph is not installed. The LLM parses a target/skills/schedule, proposes a generic graph on a cache miss, and classifies learner knowledge. It does not calculate progress, authorize access, or override dependencies.

## Data model

| Table | Purpose |
|---|---|
| users | email and scrypt password hash |
| tokens | SHA-256 token digest, user reference, expiry |
| graph_cache | normalized target/model/version hash, generic graph JSON and generation metadata |
| roadmaps | user-owned personalized graph/plan JSON, optimistic concurrency revision |
| activities | roadmap/topic reference, time, note, state and timestamp |

Roadmaps reference a snapshot of the generic graph through its cache key. Topic IDs are stable within each graph; progress belongs to the roadmap, not to the cached structure. Cache writes use a unique key and retry lookup on a competing insert. User-facing route access is checked against the roadmap owner. Schema creation is automatic for V1; migrations and advanced operational controls are future deployment work.

## Planning algorithm

1. Parse free-text goal, current skills and availability into a structured profile. Uncertain time is stored as null rather than guessed.
2. Hash the normalized target, model and graph prompt version. Retrieve a valid graph if cached, otherwise generate and validate one. Discard malformed cached content.
3. Separate hierarchy containers from leaf learning tasks; reject invalid IDs, dangling references, duplicate edges/concepts and cycles. Each prerequisite is a directed edge from prerequisite to dependent.
4. Classify each leaf task as known, partial or missing. Known tasks have zero estimated hours and are excluded from the gap progress denominator. Partial tasks use half of the base estimate as a transparent heuristic.
5. Rank each task by the model/curated importance rating plus capped downstream dependency count. Compute topological stage depth, then sort by stage and priority. Allocate cumulative effort against weekly hours when known.
6. Match curated resources by topic/concept terms, then prefer the learner's selected format and level. Return only catalog URLs. Include a short topic rationale and a resource-mapping explanation.
7. The client shows learning stages, hierarchy, concepts, gap analysis, graph, and resource panel. Completion and study activity are saved to the database.
8. Lock a task whenever required prerequisites are incomplete. Completing prerequisites unlocks dependent tasks immediately. The backend rejects direct attempts to complete locked tasks. Delayed-progress rule: a topic is in progress, has zero completed concepts, and logged minutes exceed estimated effort; suggest smaller practice steps or another resource. User can change availability and recalculate the plan while retaining progress.

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Health and mode |
| POST | `/api/auth/register` | Create account and token |
| POST | `/api/auth/login` | Authenticate |
| POST | `/api/auth/logout` | Revoke current token |
| GET | `/api/roadmaps` | List own roadmaps |
| POST | `/api/roadmaps` | Generate and save roadmap |
| GET | `/api/roadmaps/{id}` | Retrieve roadmap and progress |
| PATCH | `/api/roadmaps/{id}/topics/{topic_id}` | Save topic state, concepts, minutes and note |
| GET | `/api/roadmaps/{id}/activity` | Study history |
| PATCH | `/api/roadmaps/{id}/availability` | Recalculate schedule |
| DELETE | `/api/roadmaps/{id}` | Delete own roadmap and activity |

Example request:

```json
{
  "target": "Machine Learning",
  "current_skills": "Python, basic Statistics",
  "experience": "beginner",
  "availability": "2 hours on weekdays and 5 hours on Sunday",
  "preference": "reading"
}
```

The API schema is also available in interactive Swagger UI at `/docs`. All roadmap routes require the `Authorization: Bearer <token>` header.

## Verification boundaries

Structural validation is not expert verification. The original synopsis allows arbitrary learning targets; this is implemented by the live provider path, while the offline test mode supports only its three curated goals. No full RAG or external occupational skill dataset is included. The current resource catalog is intentionally small, not a universal learning-resource index. Authentication and deployment hardening should precede broad public use.
