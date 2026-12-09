"""D-ID photo-avatar renderer for VFX FOREX bilingual presenter reels."""
from pathlib import Path
import os, time, requests

API = "https://api.d-id.com"

def render_talking_avatar(source_url: str, script: str, voice_id: str, output: Path) -> None:
    key = os.environ["D_ID_API_KEY"].strip()
    if not key:
        raise RuntimeError("D_ID_API_KEY is empty")
    headers = {
        "Authorization": f"Basic {key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {
        "source_url": source_url,
        "script": {
            "type": "text",
            "input": script,
            "provider": {"type": "microsoft", "voice_id": voice_id},
        },
        "config": {"fluent": True},
        "name": "VFX FOREX presenter",
    }
    response = requests.post(f"{API}/talks", headers=headers, json=payload, timeout=60)
    if response.status_code not in (200, 201):
        raise RuntimeError(f"D-ID create failed ({response.status_code}): {response.text[:1000]}")
    talk_id = response.json().get("id")
    if not talk_id:
        raise RuntimeError(f"D-ID response missing talk id: {response.text[:500]}")
    deadline = time.time() + 900
    while time.time() < deadline:
        status = requests.get(f"{API}/talks/{talk_id}", headers=headers, timeout=60)
        status.raise_for_status()
        data = status.json()
        state = data.get("status")
        if state == "done":
            url = data.get("result_url")
            if not url:
                raise RuntimeError("D-ID completed without result_url")
            video = requests.get(url, timeout=180)
            video.raise_for_status()
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(video.content)
            return
        if state in ("error", "rejected", "failed"):
            raise RuntimeError(f"D-ID render {state}: {data}")
        time.sleep(8)
    raise TimeoutError(f"D-ID talk {talk_id} did not finish within 15 minutes")
