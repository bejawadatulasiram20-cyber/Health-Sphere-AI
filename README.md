# HealthSphere AI

## Live Demo

[Open HealthSphere AI](https://health-sphere-ai-sbhr.onrender.com)

A Streamlit-based healthcare organization and wellness tracking prototype with account authentication, a health profile, appointment management, medicine reminders, vitals charts, a medical-report vault, and an AI information assistant.

> **Important:** This is an educational/prototype application, not a medical device or a substitute for professional medical care. Do not use it for diagnosis, emergency decisions, or storing real patient records until it has undergone an appropriate privacy, security, and clinical review.

## Features

- Supabase authentication and per-user data access
- Personal health profile and emergency contact details
- Dashboard with medication and appointment overview
- Medicine schedule and adherence logs
- Vitals logging and trend charts
- Medical report storage using a private Supabase Storage bucket
- AI health-information chat and specialist-information helper
- Emergency information summary

## Tech stack

- Python 3.11
- Streamlit
- Supabase (Auth, Postgres, Storage, Row Level Security)
- Plotly and Pandas
- Gemini or OpenAI API (optional)

## Run locally

1. Install Python 3.11.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and fill in your own credentials. Never commit `.env`.
5. In Supabase, run `supabase/schema.sql` in the SQL Editor.
6. Create/configure your Supabase project and use its project URL and publishable/anon key. Do **not** use a `service_role` key in this app.
7. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy on Render

This repository includes `render.yaml` for a Render web service.

1. Push this project to a GitHub repository.
2. In Render, choose **New → Blueprint** and connect the repository, or create a **Web Service** from the repository.
3. If using the Blueprint, review the `health-sphere-ai` service and create it.
4. In the Render service's **Environment** settings, set:
   - `SUPABASE_URL`
   - `SUPABASE_KEY` (publishable/anon key only; never service role)
   - `GEMINI_API_KEY` or `OPENAI_API_KEY` if AI features are required
   - `AI_PROVIDER` to `gemini` or `openai`
   - `USE_SQLITE` to `false`
5. Deploy and open the generated `onrender.com` URL.

The app's SQLite fallback is intended only for local development. Render's default filesystem is ephemeral; do not rely on it for persistent user or health data. Production use should use Supabase with Row Level Security and private Storage.

## Supabase setup

Run the complete SQL file at `supabase/schema.sql` once in the Supabase SQL Editor. It creates the tables, RLS policies, and private `medical-reports` bucket policies expected by the application. Review the policies and storage configuration before using real information.

In Supabase Authentication settings, configure the site URL and allowed redirect URLs for your deployed Render URL before enabling real user registration and password reset flows.

## Security checklist

- Keep `.env` and all API keys out of GitHub.
- Use only Supabase publishable/anon credentials in this client application; never put the Supabase `service_role` key here.
- Keep the medical reports bucket private.
- Do not commit local database files, report uploads, user exports, or patient data.
- Rotate any credential that has accidentally been published.
- Use synthetic/demo data until privacy, security, retention, and access controls have been independently reviewed.

## License

Add an appropriate license before accepting external contributions or redistributing this project.
