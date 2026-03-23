# Deploy + VK Mini App Setup

## 1) Deploy backend (Railway example)

1. Create a new Railway project from this folder.
2. Set service root to `backend`.
3. Add start command:
   - `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add env vars:
   - `OPENAI_API_KEY=...`
   - `OPENAI_MODEL=gpt-4o-mini`
   - `DB_PATH=/data/app.db`
5. Add persistent volume and mount it to `/data`.
6. After deploy, verify:
   - `https://<your-backend>/health`
   - `https://<your-backend>/readiness`

## 2) Deploy frontend (Vercel/Netlify)

1. Deploy folder `frontend` as static site.
2. In `frontend/index.html`, set:
   - `apiBase` to your backend URL
   - `appLink` to your VK mini app link
3. Verify frontend opens and calls backend successfully.

## 3) Connect to VK Mini Apps

1. Open [VK Mini Apps management](https://dev.vk.com/ru/mini-apps/management/apps).
2. Create app (or open existing).
3. In settings:
   - App URL: your frontend URL
   - Allowed domains: include your frontend + backend domains
4. Get final mini app link:
   - `https://vk.com/app<APP_ID>`
5. Put this link into `window.APP_CONFIG.appLink` in `frontend/index.html`.

## 4) Final production checklist

- `VKWebAppInit` works in VK client.
- `VKWebAppGetUserInfo` returns `id` and `first_name`.
- User can complete all 7 scenes in 1-2 minutes.
- Share button opens VK share flow.
- Backend returns stable responses for:
  - `/session/start`
  - `/session/answer`
  - `/health`
  - `/readiness`
