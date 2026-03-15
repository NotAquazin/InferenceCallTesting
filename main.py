import time
import requests
from requests import RequestException
from config import LOCAL_LLM_URL, LOCAL_LLM_MODEL


def classify_review(review_text):
    prompt = f"""
You are a consumer insights analyst for a Philippine FMCG brand.

Classify the following product review into one or more of these 5 categories.
Return ONLY the applicable category names, comma-separated. No explanations.

CATEGORIES:
- Product — mentions product performance, efficacy, scent, texture, formula, or quality (e.g. "gumana", "mabango", "malambot ang damit", "works well")
- Packaging — mentions the container, sachet, bottle, seal, label, or physical condition of the pack (e.g. "natubigan", "nadurog", "leaking", "magandang pakete")
- Value — mentions price, affordability, quantity, or worth relative to cost (e.g. "sulit", "mura", "worth it", "mahal", "tipid")
- Communication — mentions the brand, advertisement, claims, or how the product was described/promoted (e.g. "as advertised", "hindi totoo yung nasa commercial", "brand trusted")
- Retail Execution — mentions availability, seller service, delivery, shipping condition, or in-store experience (e.g. "mabilis na delivery", "seller legit", "hindi available", "good packaging ng seller")

IMPORTANT RULES:
- A review can belong to multiple categories
- If a review is too short or vague to classify (e.g. "ok", "good", "👍"), return: Unclassifiable
- Respond in this exact format: Category1, Category2

REVIEW:
{review_text}
    """

    # Call a local LLM server (e.g. Ollama) over HTTP.
    payload = {
        "model": LOCAL_LLM_MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
    }

    start = time.perf_counter()
    try:
        resp = requests.post(LOCAL_LLM_URL, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        # Ollama's /api/chat format: {"message": {"role": "...", "content": "..."}}
        message = data.get("message", {})
        content = message.get("content", "")
        duration_ms = (time.perf_counter() - start) * 1000
        result_text = content.strip() if isinstance(content, str) and content else "Unclassifiable"
        return result_text, duration_ms
    except RequestException:
        duration_ms = (time.perf_counter() - start) * 1000
        return "Unclassifiable  # local LLM not reachable", duration_ms

if __name__ == "__main__":
    samples = [
        "Mabango at sulit ang sabon.",
        "Mabilis na delivery at seller legit ang sabon.",
        "super satisfied customers here⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐",
        "Mamaya or bukas pa nmin e tatry .Mag cocomment nlng po ako ulit.  Sana ok sya pag ginawa na nmin.",
        "Quality： ",
        "Packaging:thanks seller at sa Rider nio ok na ok may paninda na Uli ako ⭐✨🌟✨🌟 ",
        "Value: ",
        "ok packaging.yung order ko Antibac Downy.ang nareceive ko ay Downy Sunrise.pambenta Kasi Kaya gusto ko talaga antibac.medyu kulang siya sa lambot.kasi pangthird time Kona order sa Downy at first time ko sa inyo umorder at Nakita ko medyu Mura nakasale.amoy is okey Naman.fast delivery.",
    ]

    for review in samples:
        categories, duration_ms = classify_review(review)
        print(f"Review: {review}")
        print(f"Categories: {categories}")
        print(f"Latency: {duration_ms:.1f} ms")
        print("-" * 40)