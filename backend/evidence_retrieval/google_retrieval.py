import requests
from bs4 import BeautifulSoup


def google_search(query, api_key, cse_id, num_results=5):
    response = requests.get(
        "https://www.googleapis.com/customsearch/v1",
        params={
            "key": api_key,
            "cx": cse_id,
            "q": f"{query} (site:.org OR site:.gov)",
            "num": num_results,
        },
    )
    return response.json().get("items", [])


def extract_text(url):
    try:
        page = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        soup = BeautifulSoup(page.content, "html.parser")
        paragraphs = [
            p.get_text().strip()
            for p in soup.find_all("p")
            if len(p.get_text().strip()) > 50
        ]
        return "\n\n".join(paragraphs)
    except Exception:  # catches timeout, HTTP errors, parsing errors.
        return ""


def find_web_evidence(query, api_key, cse_id, num_results=5):
    results = google_search(query, api_key, cse_id, num_results)
    output = []
    for item in results:
        url = item.get("link", "")
        snippet = extract_text(url) or "(No extractable content)"
        output.append({
            "title": item.get("title", ""),
            "url": url,
            "snippet": snippet,
        })
    return output



