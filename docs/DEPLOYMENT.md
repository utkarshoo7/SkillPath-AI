# Deployment guide

## 1. Git repository

Extract the ZIP, open the repository root, initialize a Git repository, and push it to GitHub. Do not commit `.env`, local database files, virtual environments, `node_modules` or API keys. A `.gitignore` is included.

## 2. Railway backend

1. Create a new Railway project and add a PostgreSQL service.
2. Add a service from your GitHub repository. Set **Root Directory** to `/backend`. The provided Dockerfile installs the full dependencies and starts Uvicorn on the injected `$PORT`.
3. In Railway service settings, select the Dockerfile builder if needed. If using the supplied Railway config, set the config file path to `/backend/railway.toml` (Railway config paths are relative to the repository root).
4. Configure backend variables (replace the examples):

```dotenv
AI_MODE=live
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4.1-mini
DATABASE_URL=${{Postgres.DATABASE_URL}}
FRONTEND_URL=https://your-project.vercel.app
SERVE_OFFLINE_UI=0
```

The `Postgres` reference must match the actual name of your database service. The app converts standard `postgres://` and `postgresql://` URLs to SQLAlchemy's psycopg driver URL. For a free/no-key demonstration, set `AI_MODE=demo` and omit the key. Create a public domain for the backend and test `https://YOUR-BACKEND/api/health` and `/docs`. The health endpoint checks application responsiveness and configuration mode; it does not establish API-key validity or model quality.

The database tables are created on first startup. Existing schema changes require migrations; do not delete the production database to upgrade. Configure backups for real user records.

## 3. Vercel frontend

1. Import the same GitHub repository into Vercel.
2. Set **Root Directory** to `frontend`, framework to Vite, build command to `npm run build`, and output directory to `dist`.
3. Set environment variable `VITE_API_URL=https://YOUR-BACKEND` (no `/api` suffix). Never put `OPENAI_API_KEY` in Vercel or `VITE_*` variables.
4. Deploy. Update Railway `FRONTEND_URL` with the exact Vercel origin, no trailing slash. If using several trusted origins, enter comma-separated URLs. Redeploy after changes.

## 4. Post-deployment acceptance

- Verify HTTPS health endpoint and API docs. Sign up, sign out, and sign back in.
- Generate a Machine Learning roadmap, inspect skill gaps, zoom/pan/drag graph nodes, open a locked node and check the prerequisite reason.
- Finish a prerequisite, verify its dependent task becomes available, log study time, and reload. Check that the correct account retains its progress.
- Generate the same goal again and check cache reuse with separate learner progress. In live mode, generate a previously unseen target too.
- Check mobile layout, resource relevance/link availability, API error messages, model costs, and the browser console.
- Confirm the database survives a backend redeployment. Test PostgreSQL-specific concurrency and persistence before opening the site to others.
- If deployment fails, inspect Railway build/runtime logs and Vercel build logs. Check CORS origins, model permissions, database credentials and root directory. Do not expose secrets in screenshots.

## References

- Railway Dockerfiles: https://docs.railway.com/builds/dockerfiles
- Railway build configuration: https://docs.railway.com/builds/build-configuration
- Vercel: https://vercel.com/docs
- OpenAI model: https://developers.openai.com/api/docs/models/gpt-4.1-mini
- React Flow: https://reactflow.dev/

The deployment files are supplied but hosting accounts, live API billing and package registry access were unavailable during this build. These are execution instructions, not a claim that the app has been hosted.
