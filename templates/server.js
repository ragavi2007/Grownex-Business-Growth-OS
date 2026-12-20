/**
 * MERIDIAN local proxy server
 * -----------------------------------------------------------
 * Keeps your Anthropic API key on the server, never in the browser.
 * The frontend (apex.html / dash.html / etc.) calls this server at
 * POST http://localhost:3001/api/ask instead of calling
 * api.anthropic.com directly.
 *
 * Setup:
 *   1. npm install
 *   2. cp .env.example .env   (then paste your real key into .env)
 *   3. npm start
 *   4. Open your MERIDIAN html file through http://127.0.0.1:5501 as usual —
 *      it will now talk to this proxy instead of prompting for a key.
 * -----------------------------------------------------------
 */
require('dotenv').config();
const express = require('express');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3001;
const API_KEY = process.env.ANTHROPIC_API_KEY;

app.use(cors());
app.use(express.json({ limit: '2mb' }));

if (!API_KEY || API_KEY.includes('paste-your-key-here')) {
  console.warn('\n⚠️  No ANTHROPIC_API_KEY set. Copy .env.example to .env and add your real key.\n');
}

app.post('/api/ask', async (req, res) => {
  if (!API_KEY || API_KEY.includes('paste-your-key-here')) {
    return res.status(500).json({
      error: 'Server has no API key configured. Add ANTHROPIC_API_KEY to meridian-server/.env and restart the server.'
    });
  }

  const { system, user, maxTokens } = req.body || {};
  if (!user) {
    return res.status(400).json({ error: 'Missing "user" message in request body.' });
  }

  try {
    const response = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': API_KEY,
        'anthropic-version': '2023-06-01'
      },
      body: JSON.stringify({
        model: 'claude-sonnet-5',
        max_tokens: maxTokens || 1000,
        system: system || '',
        messages: [{ role: 'user', content: user }]
      })
    });

    const data = await response.json();

    if (!response.ok) {
      console.error('Anthropic API error:', data);
      return res.status(response.status).json({ error: data.error?.message || 'Anthropic API error' });
    }

    const text = (data.content || []).map(b => b.text || '').join('\n');
    res.json({ text });
  } catch (err) {
    console.error('Proxy error:', err);
    res.status(500).json({ error: 'Proxy server error: ' + err.message });
  }
});

app.get('/health', (req, res) => res.json({ ok: true, keyConfigured: !!API_KEY && !API_KEY.includes('paste-your-key-here') }));

app.listen(PORT, () => {
  console.log(`MERIDIAN proxy server running at http://localhost:${PORT}`);
});
