# MERIDIAN — Local API Proxy

This is the backend piece that lets `meridian.html` (your Business OS frontend)
call the Anthropic API from your own machine, without pasting a key into the
browser every time.

## Why you need this

Browsers can't safely hold a secret API key — anyone with dev tools could read
it. So instead:

```
Browser (meridian.html)  →  this local server (port 3001)  →  Anthropic API
```

Your key lives only in `.env` on your machine, never in the page itself.

## Setup (one time)

1. Get an API key from https://console.anthropic.com (Anthropic doesn't give
   out keys through Claude itself — you have to create your own account/key).
2. Open a terminal in this folder and run:
   ```
   npm install
   ```
3. Copy the example env file and paste your real key in:
   ```
   cp .env.example .env
   ```
   then open `.env` and replace `sk-ant-paste-your-key-here` with your actual key.
4. Start the server:
   ```
   npm start
   ```
   You should see: `MERIDIAN proxy server running at http://localhost:3001`

## Using it

Keep this server running in its own terminal window. Then open your
`meridian.html` (or `apex.html` / `dash.html`, whatever you've named it)
through Live Server as usual, at `http://127.0.0.1:5501/...`. Every AI Engine
button will now call `http://localhost:3001/api/ask`, which forwards to
Anthropic using your key, and returns the answer.

## Troubleshooting

- **"Failed to fetch" / network error** → the proxy server isn't running.
  Run `npm start` in this folder again.
- **"Server has no API key configured"** → you haven't filled in `.env`, or
  didn't restart the server after editing it.
- **401 / authentication error from Anthropic** → the key in `.env` is wrong
  or has been revoked. Generate a new one at console.anthropic.com.
- **CORS error** → make sure you're calling `http://localhost:3001` (this
  server) and not `https://api.anthropic.com` directly from the browser.
