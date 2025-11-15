# CropGenius Frontend

React (Vite) + Tailwind UI for uploading crop-leaf images, monitoring weather, and chatting with the multilingual AI assistant.

## Scripts

```bash
pnpm install     # or npm install / yarn
pnpm dev         # runs on http://localhost:5173
pnpm build       # production build into dist/
pnpm preview     # preview the build
```

## Environment

Create a `.env` file (or copy from `.env.local`) with:

```
VITE_API_BASE_URL=http://localhost:8000/api
```

## Features

- Image upload + metadata (crop, soil, GPS)
- Prediction card with treatment, fertilizer, irrigation steps
- Weather dashboard using Recharts
- Multilingual chat assistant (English, Kannada, Hindi)
- Toast notifications for errors/status
