# random-python-app

## What it does

You upload an image, the app mints a UUIDv7, stores the bytes in Tigris keyed by `<uuid7><ext>`, writes a row to SQLite, and 303s you to the detail page. `/raw/{id}` 302s to a one-hour presigned Tigris URL — bytes never flow through this app on the read path.

| Method | Path | Does |
| ------ | ---- | ---- |
| GET    | `/`  | Upload form + 24 most recent thumbnails |
| POST   | `/upload` | Validate type, upload, insert, redirect |
| GET    | `/i/{id}` | Detail page |
| GET    | `/raw/{id}` | 302 to a presigned Tigris URL |

## Setup

Grab a Tigris bucket and access key — the [Tigris CLI](https://www.tigrisdata.com/docs/cli/installation/) is the fastest path:

```sh
tigris buckets create my-bucket
tigris access-keys create "my-bucket-key"
tigris access-keys assign tid_xxx --bucket my-bucket --role Editor
```

Drop the credentials into `.env` (already gitignored):

```env
AWS_ENDPOINT_URL_S3=https://t3.storage.dev
AWS_ACCESS_KEY_ID=tid_xxx
AWS_SECRET_ACCESS_KEY=tsec_yyy
AWS_REGION=auto
TIGRIS_BUCKET=my-bucket
```

Run it:

```sh
uv sync
uv run main.py
```

Open `http://localhost:5001`, upload a PNG, done.

## Sharp edges

- No auth, no rate limit, no CSRF token, no deletion path.
- Content type comes straight from the upload header — we trust it.
- Thumbnails are full-resolution images. Painful on mobile.
- Upload is buffered into memory (`await file.read()`). Fine for photos, a footgun for a 4 GB video.
- If the SQLite insert fails after the Tigris upload, you get an orphan blob. No cross-system transaction.
- No tests. I know.

The Tigris skill set covers the natural next pass: `/tigris-image-optimization`, `/tigris-lifecycle-management`, `/tigris-security-access-control`.
