# yt-dlp API (Flask + Docker)

A lightweight web API wrapper around [yt-dlp](https://github.com/yt-dlp/yt-dlp), deployable on Render, Railway, or Fly.io.

## Endpoints

### `GET /`
Returns a simple status message.

### `POST /info`
**Body:**
```json
{ "url": "https://www.youtube.com/watch?v=VIDEO_ID" }
