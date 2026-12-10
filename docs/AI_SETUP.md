# Connecting an AI provider

PropManager has three AI-backed endpoints:

- `POST /api/assistant` — natural-language navigation.
- `POST /api/ai/suggest-ticket` — category and priority suggestions.
- `POST /api/tickets/{id}/ai-summary` — a short issue brief.

Without an API key the app uses its built-in deterministic fallback. To enable a provider on Vultr, put its key in the private `deploy/vultr/.env` file, then rebuild/restart the API service. The Compose stack passes these values only to Flask; they are not included in the browser bundle.

## Gemini

1. Create an API key at <https://aistudio.google.com/apikey>.
2. Set `GEMINI_API_KEY` in `deploy/vultr/.env`.
3. Recreate the API container:

   ```sh
   docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml up -d --force-recreate api
   ```

The app selects the Gemini OpenAI-compatible endpoint and default model automatically. Set `AI_MODEL` if you need a different supported model.

## Groq

1. Create a key at <https://console.groq.com/keys>.
2. Set `GROQ_API_KEY` in `deploy/vultr/.env`.
3. Recreate the API container as above.

The app selects the Groq endpoint and default model automatically.

## Other OpenAI-compatible APIs

Set `AI_API_KEY`, `AI_API_URL` (full chat/completions URL) and `AI_MODEL` in the private env file. Explicit `AI_API_KEY` takes precedence over provider-specific keys. `AI_TIMEOUT` defaults to 12 seconds.

For local development, put the same settings in `.env` at the repository root. Never put a provider key in `src/`, the frontend's `VITE_*` variables, or a committed file. AI requests may include ticket text and property context; keep the deterministic fallback for real tenant data until provider privacy settings are reviewed.

To check behavior, sign in and use the assistant or ticket suggestion. Responses identify whether `source` is `ai` or `fallback`. If an AI call fails, the API falls back rather than breaking the workspace. Inspect API container logs with:

```sh
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml logs --tail=200 api
```
