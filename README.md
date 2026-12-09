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

The workflow installs FFmpeg and Python dependencies.\n\n## Realistic AI presenter Reels (Tamil + English)\nThe pipeline supports a consistent photo-based talking presenter through the D-ID Talks API. Add repository secret `D_ID_API_KEY` and repository variable `VFX_AVATAR_IMAGE_URL` (a public HTTPS URL to the approved presenter portrait). The workflow then creates one Tamil and one English lip-synced presenter Reel, crops to 9:16, and adds VFX branding. D-ID usage is paid/credit-based; check your plan and API pricing before enabling. Without these settings, the pipeline uses the basic typography Reel fallback, not a talking avatar.\n\nTo use the generated VFX presenter portrait, upload it to `assets/vfx_presenter.jpg` in this repository, then set `VFX_AVATAR_IMAGE_URL` to `https://raw.githubusercontent.com/mastermindpltd-stack/vfx-forex-content-studio/main/assets/vfx_presenter.jpg`. Add `D_ID_API_KEY` under Settings → Secrets and variables → Actions → New repository secret. Add `VFX_AVATAR_IMAGE_URL` under Variables.\n\nThe current generated presenter portrait is a synthetic AI character, not a real person.

## Important
Educational content only. No trade signals, guaranteed returns, fabricated P&L, or investment promises. Always review generated market facts before publishing. ZIP includes private review notes; do not publish internal files.

## Website
Enable GitHub Pages: Settings → Pages → Deploy from a branch → main / root.
