# QiTAP Web Interface

React and TypeScript dashboard for the QiTAP transmon analysis API.

## Development

```bash
npm ci
npm run dev
```

The backend should be running at `http://127.0.0.1:8000`. For a production build
served directly by FastAPI:

```bash
npm run build
```

The build output is written to `dist/`, which the FastAPI backend mounts at `/`.
