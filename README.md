# Plainly Silicon

Everything behind my YouTube channel, [@plainlysilicon](https://youtube.com/@plainlysilicon): short animated videos that explain PC hardware without the jargon.

Three long videos go up every week (Monday, Wednesday and Friday) and one Short goes up every day, all at 5 a.m. Pacific.

## What's in here

- `render.py` builds the videos. Each video has its own folder in `videos/` with a `scenes.py` for its visuals.
- `tts.py` does the narration (Kokoro, voice `am_michael`).
- `youtube_upload.py` uploads and schedules videos. `youtube_update.py` edits videos that are already up.
- `calendar.json` and `shorts.json` are the schedule.
- `retitles.json` keeps the old title and description every time one changes, so anything can be undone.
- `manual-fixes.md` is my to-do list for things I still have to do by hand in YouTube Studio.
- `publish.py` puts finished files on the `media` branch so they can be posted.
- `brand/` has the logo, banner and thumbnail art. `brand_art.py` redraws the logo and banner.
- `reports/` has the weekly numbers.
- `site/` is the website. It adds new long videos by itself: `site/api/videos.js` reads the channel's public feed, and falls back to `calendar.json`.
- `AGENT.md` is the step-by-step checklist the daily runs follow.

## Setup

```
./setup.sh
```

API keys go in environment variables. None of them are in this repo.
