# BeforeYouJoin for Vercel

Deploy this web directory as the project root with the Django preset and default commands. Use Python 3.12. The pyproject entry point exposes Django over WSGI. Assets are exported from the release at build time. Singapore is selected via sin1.

The ZIP helper clones main separately, stages only the listed web source files, installs dependencies in a temporary environment, checks browser assets, initializes Neon and prompts before pushing. Use a dedicated fresh Neon database. Local accounts, private cases and historical usage stay on your PC. Create a separate cloud administrator when prompted. No public bootstrap endpoint is provided.

For manual initialization from this directory, install requirements.txt, supply DATABASE_URL privately and run python cloud.py once. Re-running applies pending migrations and skips existing active administrators. Use a direct URL for schema setup if your pooler rejects DDL. Use the pooled URL at runtime. Never commit connection strings.

Production variables
- DATABASE_URL from Neon
- BYJ_SECRET_KEY generated once, at least 50 random characters
- Optional BYJ_HOST for a custom domain without scheme or path. Vercel system domain variables must be exposed when no host is supplied.
- Optional GEMINI_API_KEY and BYJ_MODEL for AI, BRAVE_SEARCH_API_KEY for review search.
- BYJ_REGISTRATION=closed to restrict new registrations during staging.

Keep secrets scoped to Production. Use another database for previews. Check /healthz/, register a fictional member, save and reopen a case and check member access to /overview/ is denied. Verify AI with synthetic data. Back up Neon before schema changes. Keep the original local project for desktop use.
