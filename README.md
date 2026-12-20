# Plainly Silicon

Everything behind my YouTube channel, [@plainlysilicon](https://youtube.com/@plainlysilicon): short animated videos that explain PC hardware without the jargon.

One long video goes up every Saturday and two Shorts go up every day, all at 5 a.m. Pacific.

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
- `AGENT.md` is the step-by-step checklist the daily runs follow.

## Setup

```
./setup.sh
```

API keys go in environment variables. None of them are in this repo.
