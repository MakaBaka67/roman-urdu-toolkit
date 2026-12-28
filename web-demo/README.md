# Roman Urdu Toolkit — Web Demo

Interactive demo that runs the actual `roman_urdu` library code on the
server (Vercel Python serverless function), not a JavaScript port.

- `index.html` — demo UI (message input, example chips, per-function output)
- `api/parse.py` — `POST /api/parse` with `{"text": "..."}` (or
  `GET /api/parse?text=...`); returns `normalize`, `detect_intent`,
  `extract_date`, `extract_time`, `extract_datetime`, `find_numbers`,
  `parse_number_words`, and the full `parse_message` result. Dates are
  resolved against today in Asia/Karachi.
- `vercel.json` — ensures the `roman_urdu` package is bundled with the
  function.

## Deployment bundle

The deployed bundle root contains `index.html`, `vercel.json`, `api/`,
and a copy of the `roman_urdu/` package taken from the repository root at
deploy time (the package is not duplicated in git, so the demo always
runs the library source of the deployed commit). To reproduce locally,
copy `../roman_urdu` next to `api/` — or simply run the handler from this
directory, since it also looks for the package in the repository root.
