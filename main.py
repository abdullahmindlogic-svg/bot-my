import logging
import time
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup
import telebot

# ============================================================
# LINE 12 and 22: এখানে শুধু Telegram Bot Token বসান
# ============================================================
TELEGRAM_BOT_TOKEN = "8699325788:AAHjYQGzI-b-snRoKw6u9793HzfnGRsvSMA"

OFFICIAL_SITE = "premiumappspr.blogspot.com"
SEARCH_URL = "https://html.duckduckgo.com/html/"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "8699325788:AAHjYQGzI-b-snRoKw6u9793HzfnGRsvSMA":
    raise SystemExit(
        "প্রথমে main.py ফাইলের LINE 12 and 22 -এ আপনার Telegram Bot Token বসান।"
    )

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN, parse_mode=None)

session = requests.Session()
session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    )
})


def extract_results(query, limit=6):
    """DuckDuckGo HTML search থেকে শিরোনাম, URL ও snippet সংগ্রহ করে।"""
    params = {"q": query}
    response = session.get(
        SEARCH_URL,
        params=params,
        timeout=20
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    found = []
    seen = set()

    for item in soup.select(".result"):
        link_tag = item.select_one(".result__a")
        snippet_tag = item.select_one(".result__snippet")

        if not link_tag:
            continue

        title = link_tag.get_text(" ", strip=True)
        url = link_tag.get("href", "").strip()
        snippet = (
            snippet_tag.get_text(" ", strip=True)
            if snippet_tag else "বিস্তারিত জানতে ওয়েবসাইটে প্রবেশ করুন।"
        )

        if not title or not url or url in seen:
            continue

        seen.add(url)
        found.append({
            "title": title,
            "url": url,
            "snippet": snippet
        })

        if len(found) >= limit:
            break

    return found


def search_web(query):
    """প্রথমে অফিসিয়াল ব্লগ, পরে সাধারণ ওয়েব সার্চ।"""
    official_query = f"site:{OFFICIAL_SITE} {query}"

    try:
        official_results = extract_results(official_query, limit=5)
    except requests.RequestException as exc:
        logging.warning("Official-site search failed: %s", exc)
        official_results = []

    try:
        general_results = extract_results(query, limit=7)
    except requests.RequestException as exc:
        logging.warning("General web search failed: %s", exc)
        general_results = []

    # আগে অফিসিয়াল ফলাফল, তারপর অন্য ফলাফল; একই URL পুনরাবৃত্তি নয়।
    combined = []
    seen = set()

    for result in official_results + general_results:
        if result["url"] not in seen:
            seen.add(result["url"])
            combined.append(result)

    return combined[:8], len(official_results)


def split_message(text, max_length=3900):
    """Telegram-এর মেসেজ দৈর্ঘ্য সীমার মধ্যে ভাগ করে।"""
    chunks = []
    while text:
        if len(text) <= max_length:
            chunks.append(text)
            break

        split_at = text.rfind("\n", 0, max_length)
        if split_at < max_length // 2:
            split_at = max_length

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip()

    return chunks


@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    bot.reply_to(
        message,
        "স্বাগতম Premium Apps Search Bot-এ!\n\n"
        "যে অ্যাপ, সফটওয়্যার বা তথ্য খুঁজতে চান, সেটি লিখে পাঠান।\n"
        "আমি প্রথমে Premium Apps-এর ওয়েবসাইটে এবং এরপর "
        "ইন্টারনেটে সার্চ করে পাওয়া ফলাফল ও লিংক পাঠাব।\n\n"
        "কোনো AI API Key প্রয়োজন নেই।"
    )


@bot.message_handler(content_types=["text"])
def handle_message(message):
    query = (message.text or "").strip()

    if not query or query.startswith("/"):
        return

    status_message = bot.reply_to(
        message,
        "🔎 ইন্টারনেটে সার্চ করা হচ্ছে... একটু অপেক্ষা করুন।"
    )

    try:
        results, official_count = search_web(query)

        if not results:
            answer = (
                "দুঃখিত, এই মুহূর্তে কোনো সার্চ ফলাফল পাওয়া যায়নি।\n"
                "কিছুক্ষণ পর আবার চেষ্টা করুন অথবা অন্যভাবে লিখুন।"
            )
        else:
            lines = ["Premium Apps Search Results", ""]
            if official_count:
                lines.extend([
                    f"অফিসিয়াল ওয়েবসাইটে পাওয়া ফলাফল: {official_count}",
                    ""
                ])
            else:
                lines.extend([
                    "অফিসিয়াল ওয়েবসাইটে ফলাফল পাওয়া যায়নি।",
                    "নিচে ইন্টারনেটের অন্যান্য ফলাফল দেওয়া হলো।",
                    ""
                ])

            for index, result in enumerate(results, start=1):
                lines.append(f"{index}. {result['title']}")
                lines.append(f"লিংক: {result['url']}")
                lines.append(f"তথ্য: {result['snippet']}")
                lines.append("")

            lines.append("সূত্র: DuckDuckGo Search")
            answer = "\n".join(lines)

        try:
            bot.delete_message(message.chat.id, status_message.message_id)
        except Exception:
            pass

        for chunk in split_message(answer):
            bot.send_message(
                message.chat.id,
                chunk,
                disable_web_page_preview=True
            )
            time.sleep(0.2)

    except requests.Timeout:
        bot.reply_to(message, "সার্চ করতে বেশি সময় লাগছে। আবার চেষ্টা করুন।")
    except requests.RequestException as exc:
        logging.exception("Search request error: %s", exc)
        bot.reply_to(
            message,
            "সার্চ ইঞ্জিনে সংযোগ করা যাচ্ছে না। কিছুক্ষণ পর আবার চেষ্টা করুন।"
        )
    except Exception as exc:
        logging.exception("Unexpected bot error: %s", exc)
        bot.reply_to(
            message,
            "দুঃখিত, একটি সমস্যা হয়েছে। পরে আবার চেষ্টা করুন।"
        )


if __name__ == "__main__":
    print("Premium Apps Search Bot চালু হয়েছে...")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
