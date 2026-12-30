# Gemini thumbnail art (owner's idea, Dec 30, 2026)

Gemini draws the background art (no text); code adds the words, prices and logo, so numbers stay sharp and correct.

1. Open a separate Chrome profile with remote debugging, on the owner's computer, and let the owner sign in to Google once (it stays signed in):
   - Mac: `open -na "Google Chrome" --args --user-data-dir=$HOME/.plainly-gemini-chrome --remote-debugging-port=9222 https://gemini.google.com/app`
   - Windows (PowerShell): `& "C:\Program Files\Google\Chrome\Application\chrome.exe" --user-data-dir="$env:USERPROFILE\.plainly-gemini-chrome" --remote-debugging-port=9222 https://gemini.google.com/app`
2. Put the prompt in `prompt.txt` (ask for "no text, no letters, no numbers, no logos"; keep the top third empty for words) and run `node round.mjs <name>` (Node 22+): it sends the prompt, waits for the image and saves `out/<name>.png`.
3. Make the overlay in the repo (transparent 2560x1440 PNG: brand words via `styled()`, price `tag()`s, logo plate as in `brand_thumb.py`), push it, then `node compose.mjs out/<name>.png <raw overlay URL> out/thumb.jpg`.
4. Upload: YouTube Studio in that window (`node studio_thumb.mjs <videoId> out/thumb.jpg <authuser>`, the Google account that owns Plainly Silicon), or move the JPEG into the repo and use the API.

First result: the used-GPU cover (Jan 1, 2027): `brand/gemini/32-used-gpu-overlay.png` on Gemini art of a worn card vs a boxed new card.
