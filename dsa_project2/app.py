from flask import Flask, render_template, request
import json
import asyncio
from crawler import crawl
from search_utils import compute_tfidf, search_query, generate_snippet

app = Flask(__name__)

def load_data():
    try:
        with open("documents.json") as f:
            documents = json.load(f)

        with open("titles.json") as f:
            titles = json.load(f)

        with open("index.json") as f:
            index = json.load(f)

    except:
        documents, titles, index = {}, {}, {}

    return documents, titles, index

@app.route("/", methods=["GET", "POST"])
def home():
    results = []
    message = ""

    if request.method == "POST":

        action = request.form.get("action")

        # CRAWL ACTION

        if action == "crawl":
            start_url = request.form["start_url"]
            keywords = request.form["keywords"].split(",")
            keywords = [k.strip() for k in keywords]

            asyncio.run(crawl(start_url, keywords, max_pages=10))

            message = "Crawling & indexing completed!"

        # SEARCH ACTION
        
        elif action == "search":
            query = request.form["query"].lower()

            documents, titles, index = load_data()


            terms = query.split()
            tfidf_scores = compute_tfidf(documents, index, terms)

            matched_urls = set()

            for term in terms:
                if term in index:
                    matched_urls.update(index[term])

            ranked = sorted(
                matched_urls,
                key=lambda url: tfidf_scores.get(url, 0),
                reverse=True
            )

            for url in ranked:
                doc_text = documents.get(url, "")

                results.append({
                    "title": titles.get(url, "No Title"),
                    "url": url,
                    "score": round(tfidf_scores.get(url, 0), 2),
                    "snippet": generate_snippet(doc_text, query)
                })

    return render_template("index.html", results=results, message=message)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)

