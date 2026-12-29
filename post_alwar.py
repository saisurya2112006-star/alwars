import json
import os
import re
import time
import requests
from bs4 import BeautifulSoup

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
STATE_FILE = "alwars_state.json"
MAX_CHARS = 3500  # Safely under Discord's 4096-char embed limit

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

ALWARS = [
    {
        "name": "Mudal Alwars (Poigai, Bhoothath & Pey Alwars)",
        "thirunakshatram": "Aippasi – Thiruvonam, Avittam & Sadhayam",
        "avatara_sthalam": "Thiruvekka (Kanchipuram), Thirukkadalmallai & Thirumayilai",
        "amsam": "Panchajanyam (Conch), Kaumodaki (Mace) & Nandakam (Sword)",
        "works": "Mudhal, Irandam & Munram Thiruvandhadhi",
        "url": "https://acharyas.koyil.org/index.php/2012/10/22/mudhalazhwargal-english/",
    },
    {
        "name": "Thirumazhisai Alwar (Bhaktisara)",
        "thirunakshatram": "Thai – Magam",
        "avatara_sthalam": "Thirumazhisai",
        "amsam": "Sudarshana Chakram (Lord's Discus)",
        "works": "Nanmugan Thiruvandhadhi, Thiruchandha Viruththam",
        "url": "https://acharyas.koyil.org/index.php/2013/01/16/thirumazhisai-azhwar-english/",
    },
    {
        "name": "Nammalwar (Sri Satakopa)",
        "thirunakshatram": "Vaigasi – Visakam",
        "avatara_sthalam": "Thirukkurugur (Alwar Thirunagari)",
        "amsam": "Vishwaksenar (Senai Mudhaliar)",
        "works": "Thiruviruththam, Thiruvasiriyam, Periya Thiruvandhadhi, Thiruvaimozhi",
        "url": "https://acharyas.koyil.org/index.php/2012/08/18/nammazhwar-english/",
    },
    {
        "name": "Madhurakavi Alwar",
        "thirunakshatram": "Chithirai – Chithirai",
        "avatara_sthalam": "Thirukkolur",
        "amsam": "Kumudar / Garudar",
        "works": "Kanninun Chiruthambu",
        "url": "https://acharyas.koyil.org/index.php/2013/01/17/madhurakavi-azhwar-english/",
    },
    {
        "name": "Kulasekara Alwar",
        "thirunakshatram": "Masi – Punarpoosam",
        "avatara_sthalam": "Thiruvanjikkalam",
        "amsam": "Kaustubha Mani (Lord's Gem)",
        "works": "Perumal Thirumozhi, Mukunda Mala",
        "url": "https://acharyas.koyil.org/index.php/2013/01/18/kulasekara-azhwar-english/",
    },
    {
        "name": "Periyalwar (Vishnuchittha)",
        "thirunakshatram": "Aani – Swathi",
        "avatara_sthalam": "Srivilliputhur",
        "amsam": "Garuda",
        "works": "Thiruppallandu, Periyalwar Thirumozhi",
        "url": "https://acharyas.koyil.org/index.php/2013/01/20/periyazhwar-english/",
    },
    {
        "name": "Andal (Goda Devi)",
        "thirunakshatram": "Aadi – Pooram",
        "avatara_sthalam": "Srivilliputhur",
        "amsam": "Bhoomi Piratti",
        "works": "Thiruppavai, Nachiyar Thirumozhi",
        "url": "https://acharyas.koyil.org/index.php/2012/12/16/andal-english/",
    },
    {
        "name": "Thondaradippodi Alwar (Vipranarayana)",
        "thirunakshatram": "Margazhi – Kettai",
        "avatara_sthalam": "Thirumandangudi",
        "amsam": "Vanamala (Lord's Garland)",
        "works": "Thirumalai, Thiruppalliyezhuchi",
        "url": "https://acharyas.koyil.org/index.php/2013/01/08/thondaradippodi-azhwar-english/",
    },
    {
        "name": "Thiruppan Alwar (Munivahana)",
        "thirunakshatram": "Karthigai – Rohini",
        "avatara_sthalam": "Uraiyur (Thirukkozhi)",
        "amsam": "Srivatsam (Mark on Lord's Chest)",
        "works": "Amalanadhipiran",
        "url": "https://acharyas.koyil.org/index.php/2013/01/21/thiruppanazhwar-english/",
    },
    {
        "name": "Thirumangai Alwar (Sri Parakala)",
        "thirunakshatram": "Karthigai – Karthigai",
        "avatara_sthalam": "Thirukkuraiyalur",
        "amsam": "Sarngam (Lord's Bow)",
        "works": "Periya Thirumozhi, Thirukkurundhandagam, Thirunedundhandagam, Thiruvezhukkurrirukkai, Siriya & Periya Thirumadal",
        "url": "https://acharyas.koyil.org/index.php/2013/01/23/thirumangai-azhwar-english/",
    },
]


def load_state():
    if not os.path.exists(STATE_FILE):
        return {"alwar_index": 0, "part_index": 0}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def fetch_html(url, retries=3):
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as e:
            if attempt == retries:
                raise RuntimeError(f"Failed to fetch {url} after {retries} attempts: {e}")
            time.sleep(3 * attempt)


def extract_alwar_image(soup, content):
    """Finds the main Alwar photo from the article (or og:image fallback)."""
    for img in content.find_all("img", src=True):
        src = img.get("data-orig-file") or img.get("src", "")
        if src.startswith("http") and "gravatar" not in src and "emoji" not in src:
            return src.split("?")[0]  # Strip resize query params for full quality

    og_image = soup.find("meta", property="og:image")
    if og_image and og_image.get("content", "").startswith("http"):
        return og_image["content"]

    return None


def fetch_story_data(url):
    html = fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    content = soup.find("div", class_="entry-content") or soup.find("article")
    if not content:
        raise RuntimeError(f"Could not find article content at {url}")

    image_url = extract_alwar_image(soup, content)

    # Remove WordPress share buttons, scripts, and navigation widgets
    for unwanted in content.find_all(["script", "style", "div"], class_=re.compile(r"sharedaddy|jp-relatedposts|wpcnt")):
        unwanted.decompose()

    paragraphs = []
    for elem in content.find_all(["p", "li", "h2", "h3", "blockquote"]):
        if elem.find_parent(["li", "blockquote"]):
            continue

        text = re.sub(r"\s+", " ", elem.get_text(" ", strip=True)).strip()
        if not text:
            continue

        lower = text.lower()
        if (
            lower.startswith("adiyen ")
            or lower.startswith("archived in ")
            or lower.startswith("his archavathara anubhavam")
            or lower.startswith("her archavathara anubhavam")
            or lower.startswith("we will discuss about ")
        ):
            break

        if lower.startswith("in the previous article") or lower.startswith("sri:") or lower.startswith("srimathe "):
            continue

        if elem.name == "li":
            text = f"• {text}"
        elif elem.name in ("h2", "h3"):
            text = f"**{text}**"

        paragraphs.append(text)

    if not paragraphs:
        raise RuntimeError(f"No story paragraphs extracted from {url}")

    # Split cleanly into chunks under MAX_CHARS
    parts = []
    current = ""
    for para in paragraphs:
        if len(para) > MAX_CHARS:
            if current:
                parts.append(current.strip())
                current = ""
            sentences = re.split(r"(?<=[.!?])\s+", para)
            for s in sentences:
                while len(s) > MAX_CHARS:
                    parts.append(s[:MAX_CHARS].strip())
                    s = s[MAX_CHARS:].strip()
                if len(current) + len(s) + 1 <= MAX_CHARS:
                    current += (" " if current else "") + s
                else:
                    if current:
                        parts.append(current.strip())
                    current = s
            continue

        addition = ("\n\n" if current else "") + para
        if len(current) + len(addition) <= MAX_CHARS:
            current += addition
        else:
            parts.append(current.strip())
            current = para

    if current.strip():
        parts.append(current.strip())

    return parts, image_url


def send_webhook(payload, retries=3):
    for attempt in range(1, retries + 1):
        resp = requests.post(WEBHOOK_URL, json=payload, timeout=30)
        if resp.status_code in (200, 204):
            return
        if resp.status_code == 429:
            retry_after = resp.json().get("retry_after", 5)
            time.sleep(retry_after)
            continue
        if attempt == retries:
            raise RuntimeError(f"Discord webhook failed ({resp.status_code}): {resp.text}")
        time.sleep(3)


def main():
    state = load_state()
    alwar_idx = state.get("alwar_index", 0) % len(ALWARS)
    part_idx = state.get("part_index", 0)

    alwar = ALWARS[alwar_idx]
    parts, image_url = fetch_story_data(alwar["url"])

    if part_idx >= len(parts):
        part_idx = 0

    is_intro_part = part_idx == 0
    has_next_part = part_idx + 1 < len(parts)
    part_label = "Introduction & Part 1" if is_intro_part else f"Part {part_idx + 1}"

    embed = {
        "title": f"🪷 {alwar['name']} — {part_label} of {len(parts)}",
        "description": parts[part_idx],
        "color": 15844367,  # Gold
        "footer": {
            "text": (
                f"Alwar Entry {alwar_idx + 1}/{len(ALWARS)} • "
                f"Part {part_idx + 1}/{len(parts)} • Source: acharyas.koyil.org"
            )
        },
    }

    # Part 1 only: add Bio Intro Fields + Alwar Photo
    if is_intro_part:
        embed["fields"] = [
            {"name": "🗓️ Thirunakshatram", "value": alwar["thirunakshatram"], "inline": True},
            {"name": "📍 Avatara Sthalam", "value": alwar["avatara_sthalam"], "inline": True},
            {"name": "✨ Amsam", "value": alwar["amsam"], "inline": False},
            {"name": "📜 Divya Prabandham Works", "value": alwar["works"], "inline": False},
        ]
        if image_url:
            embed["image"] = {"url": image_url}

    # 1. Post the main story embed
    send_webhook({"embeds": [embed]})
    print(f"Posted story: {alwar['name']} ({part_label} of {len(parts)})")

    # 2. Post the separate link message (easy to delete after next part is posted)
    time.sleep(1.5)
    if has_next_part:
        link_msg = (
            f"📖 **Want to continue reading right now?** Read the full story here: <{alwar['url']}>\n"
            f"⏳ Or wait for **Part {part_idx + 2}** tomorrow at **9:00 AM IST**!"
        )
    else:
        link_msg = (
            f"📖 **Full story link:** <{alwar['url']}>\n"
            f"🌅 Tomorrow at **9:00 AM IST**, we begin the next Alwar's charithram!"
        )

    send_webhook({"content": link_msg})
    print("Posted separate read-more link message.")

    # Advance state
    if has_next_part:
        state["alwar_index"] = alwar_idx
        state["part_index"] = part_idx + 1
    else:
        state["alwar_index"] = (alwar_idx + 1) % len(ALWARS)
        state["part_index"] = 0

    save_state(state)


if __name__ == "__main__":
    main()
