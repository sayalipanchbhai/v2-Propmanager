# Connecting a free AI provider

PropManager already has three AI-backed endpoints wired up:

- `POST /api/assistant` — natural-language navigation ("take me to urgent requests")
- `POST /api/ai/suggest-ticket` — suggested category and priority for a new request
- `POST /api/tickets/{id}/ai-summary` — a short ticket brief

With no key configured they return the built-in deterministic fallback, so the
app works fully without any external service. To use a real model, add **one**
env var — no code changes are needed.

## Option A — Google Gemini (free tier)

1. Open <https://aistudio.google.com/apikey> and create an API key.
2. Add it to Vercel as a production secret:

   ```sh
   vercel env add GEMINI_API_KEY production
   ```

   Paste the key at the prompt. It is stored as a hidden secret and never
   printed or committed.

3. Redeploy:

   ```sh
   vercel deploy --prod --yes
   ```

The app automatically uses:

- `AI_API_URL` = `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`
- `AI_MODEL` = `gemini-2.5-flash`

Override `AI_MODEL` in Vercel if you want a different Gemini model.

## Option B — Groq (free tier)

1. Create a key at <https://console.groq.com/keys>.
2. Add it to Vercel:

   ```sh
   vercel env add GROQ_API_KEY production
   ```

3. Redeploy.

Defaults to `https://api.groq.com/openai/v1/chat/completions` and
`llama-3.3-70b-versatile`.

## Option C — any OpenAI-compatible endpoint

Set all three explicitly (works with OpenAI, OpenRouter, Ollama, etc.):

```sh
vercel env add AI_API_KEY production
vercel env add AI_API_URL production      # full chat/completions URL
vercel env add AI_MODEL production
```

If both a provider key and `AI_API_KEY` are set, `AI_API_KEY` wins.

## Local development

Copy `.env.example` to `.env`, uncomment `GEMINI_API_KEY=` or `GROQ_API_KEY=`
and paste your key, then run the Flask API normally. `AI_TIMEOUT` defaults to
12 seconds (free tiers can be slower than paid APIs).

## Verify

Sign in as any demo persona and call one of the endpoints:

```sh
vercel curl /api/assistant -- --silent -b /tmp/cookies \
  -X POST -H 'Content-Type: application/json' \
  -H "X-CSRF-Token: $TOKEN" \
  -d '{"message":"Take me to the urgent requests"}'
```

The response includes `"source":"ai"` when a model answered, or `"source":"fallback"`
when the deterministic path was used. Also useful: check Vercel runtime logs with
`vercel logs` — a failed AI call is swallowed and the fallback is returned, so
the UI never breaks.

## Cost, latency and privacy

- Gemini and Groq both have free tiers; the prompts here are tiny (a few hundred
  tokens), so demo usage stays within them. Check each provider's current limits.
- An AI call adds roughly 0.5–2 s to those three endpoints only. They are
  on-demand and not part of page loading, so normal browsing stays fast.
- Workspace context (property titles, ticket text, counts) is sent to the chosen
  provider. This is fine with the seeded demo personas. For real tenant data,
  review the provider's data-policy settings first, or keep the fallback.
- Never put an API key in `src/`, `docs/`, or any committed file.
