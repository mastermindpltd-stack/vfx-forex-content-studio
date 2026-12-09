# VFX FOREX AI CONTENT STUDIO

Premium bilingual (Tamil + English) Forex education content factory.

## Daily pack
- 2 branded feed posts
- 1 five-slide carousel
- 2 vertical Reels with generated voiceover audio and subtitles
- 3 Stories
- Captions, hashtags, disclaimers, source notes
- ZIP published to the website

## Schedule
GitHub Actions runs daily at 01:30 UTC (07:00 IST). You can also run it manually.

## Setup
Add these GitHub Actions repository secrets:
- `OPENAI_API_KEY` (recommended): AI topic/script generation. Without it, safe curated fallback scripts are used.
- `TTS_PROVIDER` optional: `edge` (default) or `openai`.
- `OPENAI_TTS_VOICE` optional: defaults to `alloy`.

The workflow installs FFmpeg and Python dependencies. Edge TTS is used by default; OpenAI TTS requires OPENAI_API_KEY.

## Important
Educational content only. No trade signals, guaranteed returns, fabricated P&L, or investment promises. Always review generated market facts before publishing. ZIP includes private review notes; do not publish internal files.

## Website
Enable GitHub Pages: Settings → Pages → Deploy from a branch → main / root.
