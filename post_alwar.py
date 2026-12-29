import json
import os
import re
import time
import requests
from bs4 import BeautifulSoup

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
STATE_FILE = "alwars_state.json"
MAX_CHARS = 3500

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
        "num": 1,
        "name": "Mudal Alwars (Poigai, Bhoothath & Pey Alwars)",
        "real_names": "Kasara Yogi (Poigai), Bhutha Yogi (Bhoothath), Mahada Yogi (Pey)",
        "avatara_sthalam": "Thiruvekka (Kanchipuram), Thirukkadalmallai (Mahabalipuram) & Thirumayilai (Mylapore)",
        "thirunakshatram": "Aippasi – Thiruvonam, Avittam & Sadhayam",
        "amsam": "Panchajanyam (Conch), Kaumodaki (Mace) & Nandakam (Sword)",
        "acharyan": "Senai Mudhaliar (Vishwaksenar)",
        "works": "Mudhal, Irandam & Munram Thiruvandhadhi",
        "url": "https://acharyas.koyil.org/index.php/2012/10/22/mudhalazhwargal-english/",
    },
    {
        "num": 2,
        "name": "Thirumazhisai Alwar",
        "real_names": "Bhaktisara, Sivavakkiyar",
        "avatara_sthalam": "Thirumazhisai (near Chennai)",
        "thirunakshatram": "Thai – Magam",
        "amsam": "Sudarshana Chakram (Lord's Discus)",
        "acharyan": "Pey Alwar",
        "works": "Nanmugan Thiruvandhadhi, Thiruchandha Viruththam",
        "url": "https://acharyas.koyil.org/index.php/2013/01/16/thirumazhisai-azhwar-english/",
    },
    {
        "num": 3,
        "name": "Nammalwar",
        "real_names": "Maran, Sri Satakopa, Parankusa, Vakula Bhushana",
        "avatara_sthalam": "Thirukkurugur (Alwar Thirunagari)",
        "thirunakshatram": "Vaigasi – Visakam",
        "amsam": "Vishwaksenar (Senai Mudhaliar)",
        "acharyan": "Senai Mudhaliar",
        "works": "Thiruviruththam, Thiruvasiriyam, Periya Thiruvandhadhi, Thiruvaimozhi",
        "url": "https://acharyas.koyil.org/index.php/2012/08/18/nammazhwar-english/",
    },
    {
        "num": 4,
        "name": "Madhurakavi Alwar",
        "real_names": "Madhurakavi, Innisai Padiyar",
        "avatara_sthalam": "Thirukkolur",
        "thirunakshatram": "Chithirai – Chithirai",
        "amsam": "Kumudar / Garudar",
        "acharyan": "Nammalwar",
        "works": "Kanninun Chiruthambu",
        "url": "https://acharyas.koyil.org/index.php/2013/01/17/madhurakavi-azhwar-english/",
    },
    {
        "num": 5,
        "name": "Kulasekara Alwar",
        "real_names": "Kulasekara Perumal, Kolli Kavalan, Koodal Nayagan",
        "avatara_sthalam": "Thiruvanjikkalam (Kerala)",
        "thirunakshatram": "Masi – Punarpoosam",
        "amsam": "Kaustubha Mani (Lord's Gem)",
        "acharyan": "Senai Mudhaliar",
        "works": "Perumal Thirumozhi, Mukunda Mala",
        "url": "https://acharyas.koyil.org/index.php/2013/01/18/kulasekara-azhwar-english/",
    },
    {
        "num": 6,
        "name": "Periyalwar",
        "real_names": "Vishnuchittha, Bhattar Piran",
        "avatara_sthalam": "Srivilliputhur",
        "thirunakshatram": "Aani – Swathi",
        "amsam": "Garuda",
        "acharyan": "Senai Mudhaliar",
        "works": "Thiruppallandu, Periyalwar Thirumozhi",
        "url": "https://acharyas.koyil.org/index.php/2013/01/20/periyazhwar-english/",
    },
    {
        "num": 7,
        "name": "Andal",
        "real_names": "Goda Devi, Kodhai Nachiyar, Choodikodutha Sudarkodi",
        "avatara_sthalam": "Srivilliputhur",
        "thirunakshatram": "Aadi – Pooram",
        "amsam": "Bhoomi Piratti",
        "acharyan": "Periyalwar",
        "works": "Thiruppavai, Nachiyar Thirumozhi",
        "url": "https://acharyas.koyil.org/index.php/2012/12/16/andal-english/",
    },
    {
        "num": 8,
        "name": "Thondaradippodi Alwar",
        "real_names": "Vipranarayana, Bhaktanghrirenu",
        "avatara_sthalam": "Thirumandangudi",
        "thirunakshatram": "Margazhi – Kettai",
        "amsam": "Vanamala (Lord's Garland)",
        "acharyan": "Senai Mudhaliar",
        "works": "Thirumalai, Thiruppalliyezhuchi",
        "url": "https://acharyas.koyil.org/index.php/2013/01/08/thondaradippodi-azhwar-english/",
    },
    {
        "num": 9,
        "name": "Thiruppan Alwar",
        "real_names": "Munivahana, Pan Perumal, Yogivaha",
        "avatara_sthalam": "Uraiyur (Thirukkozhi)",
        "thirunakshatram": "Karthigai – Rohini",
        "amsam": "Srivatsam (Mark on Lord's Chest)",
        "acharyan": "Senai Mudhaliar",
        "works": "Amalanadhipiran",
        "url": "https://acharyas.koyil.org/index.php/2013/01/21/thiruppanazhwar-english/",
    },
    {
        "num": 10,
        "name": "Thirumangai Alwar",
        "real_names": "Neelan, Kaliyan, Sri Parakala, Thirumangai Mannan",
        "avatara_sthalam": "Thirukkuraiyalur",
        "thirunakshatram": "Karthigai – Karthigai",
        "amsam": "Sarngam (Lord's Bow)",
        "acharyan": "Sriman Narayanan",
        "works": "Periya Thirumozhi, Thirukkurundhandagam, Thirunedundhandagam, Thiruvezhukkurrirukkai, Siriya & Periya Thirumadal",
        "url": "https://acharyas.koyil.org/index.php/2013/01/23/thirumangai-azhwar-english/",
    },
]


def clean_koyil_text(text):
    """Fixes koyil.org's mixed-case transliteration (e.g., kAnchipuram -> Kanchipuram)."""
    def fix_word(match):
        w = match.group(0)
        # Keep normal words and ALL-CAPS acronyms untouched; fix weird mid-word capitals
        if any(c.isupper() for c in w[1:]) and not w.isupper():
            w = w.lower()
        return w

    text = re.sub(r"\b[A-Za-z]+\b", fix_word, text)
    # Capitalize the start of sentences
    text = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), text)
    # Capitalize common Sri Vaishnava proper nouns cleanly
    proper_nouns = [
        "alwar", "azhwar", "azhwars", "alwars", "perumal", "emperuman", "sriman",
        "narayana", "narayanan", "vishnu", "krishna", "rama", "ranganatha", "srirangam",
        "kanchipuram", "srivilliputhur", "thirukkovilur", "poigai", "bhoothath", "pey",
        "nammalwar", "nammazhwar", "andal", "periyalwar", "periyazhwar", "thirumangai",
        "kulasekara", "thirumazhisai", "madhurakavi", "thondaradippodi", "thiruppan",
        "garuda", "lakshmi", "piratti", "vedas", "prabandham", "thiruvaimozhi", "thiruppavai",
    ]
    for noun in proper_nouns:
        text = re.sub(rf"\b{noun}\b", noun.capitalize(), text, flags=re.IGNORECASE)
    return text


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
                raise RuntimeError(f"Failed to fetch {url}: {e}")
            time.sleep(3 * attempt)


def extract_alwar_image(soup, content):
    for img in content.find_all("img", src=True):
        src = img.get("data-orig-file") or img.get("src", "")
        if src.startswith("http") and "gravatar" not in src and "emoji" not in src:
            return src.split("?")[0]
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

    for unwanted in content.find_all(["script", "style", "div"], class_=re.compile(r"sharedaddy|jp-relatedposts|wpcnt")):
        unwanted.decompose()

    paragraphs = []
    skip_prefixes = (
        "thirunakshathram", "avathara sthalam", "acharyan", "works :", "works:",
        "in the previous article", "sri:", "srimathe ", "place :", "star :",
    )

    for elem in content.find_all(["p", "li", "h2", "h3", "blockquote"]):
        if elem.find_parent(["li", "blockquote"]):
            continue

        raw_text = re.sub(r"\s+", " ", elem.get_text(" ", strip=True)).strip()
        if not raw_text:
            continue

        lower = raw_text.lower()
        if (
            lower.startswith("adiyen ")
            or lower.startswith("archived in ")
            or lower.startswith("his archavathara anubhavam")
            or lower.startswith("her archavathara anubhavam")
            or lower.startswith("we will discuss about ")
        ):
            break

        # Skip koyil.org's raw bio lines since we show a clean Kavi Parichaya card
        if lower.startswith(skip_prefixes):
            continue

        text = clean_koyil_text(raw_text)

        if elem.name == "li":
            text = f"• {text}"
        elif elem.name in ("h2", "h3"):
            text = f"**{text}**"

        paragraphs.append(text)

    if not paragraphs:
        raise RuntimeError(f"No story paragraphs extracted from {url}")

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
            time.sleep(resp.json().get("retry_after", 5))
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

    is_intro = part_idx == 0
    has_next = part_idx + 1 < len(parts)
    embeds = []

    # 1. On Part 1 only: Send Kavi Parichaya Card (with Photo) FIRST
    if is_intro:
        parichaya_embed = {
            "title": f"🪷 {alwar['num']}. {alwar['name']} — Parichaya",
            "color": 15844367,  # Gold
            "fields": [
                {"name": "📛 Real / Other Names", "value": alwar["real_names"], "inline": False},
                {"name": "📍 Avatara Sthalam (Birthplace)", "value": alwar["avatara_sthalam"], "inline": False},
                {"name": "🗓️ Thirunakshatram", "value": alwar["thirunakshatram"], "inline": True},
                {"name": "✨ Amsam", "value": alwar["amsam"], "inline": True},
                {"name": "🙏 Acharyan", "value": alwar["acharyan"], "inline": True},
                {"name": "📜 Divya Prabandham Works", "value": alwar["works"], "inline": False},
            ],
        }
        if image_url:
            parichaya_embed["image"] = {"url": image_url}
        embeds.append(parichaya_embed)

    # 2. Story Embed (starts cleanly from birth)
    story_embed = {
        "title": f"📖 {alwar['num']}. {alwar['name']} — Life Story (Part {part_idx + 1} of {len(parts)})",
        "description": parts[part_idx],
        "color": 15105570,  # Deep Saffron
        "footer": {
            "text": f"Entry {alwar['num']}/{len(ALWARS)} • Part {part_idx + 1}/{len(parts)} • Sri Vaishnava Guruparampara"
        },
    }
    embeds.append(story_embed)

    send_webhook({"embeds": embeds})
    print(f"Posted: {alwar['num']}. {alwar['name']} (Part {part_idx + 1}/{len(parts)})")

    # 3. Separate link message (easy to delete after next part posts)
    time.sleep(1.5)
    if has_next:
        link_msg = (
            f"🔗 **Want to read ahead?** Full story: <{alwar['url']}>\n"
            f"⏳ Or wait for **Part {part_idx + 2}** tomorrow at **9:00 AM IST**!"
        )
    else:
        link_msg = (
            f"🔗 **Full story link:** <{alwar['url']}>\n"
            f"🌅 Tomorrow at **9:00 AM IST**, we begin the next Alwar's charithram!"
        )

    send_webhook({"content": link_msg})

    # Advance state
    if has_next:
        state["alwar_index"] = alwar_idx
        state["part_index"] = part_idx + 1
    else:
        state["alwar_index"] = (alwar_idx + 1) % len(ALWARS)
        state["part_index"] = 0

    save_state(state)


if __name__ == "__main__":
    main()
