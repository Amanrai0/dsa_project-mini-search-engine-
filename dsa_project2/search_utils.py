import math
from collections import Counter

def compute_tfidf(documents, index, query_terms):
    N = len(documents)
    scores = {}

    for url, text in documents.items():
        word_counts = Counter(text.lower().split())
        score = 0

        for term in query_terms:
            if term in word_counts and term in index:
                tf = word_counts[term]
                df = len(index[term])
                idf = math.log(N / (df + 1))
                score += tf * idf

        scores[url] = score

    return scores


def search_query(query, index):
    words = query.lower().split()
    matched_urls = set()

    for word in words:
        if word in index:
            matched_urls.update(index[word])

    return matched_urls

def generate_snippet(text, query, window=60):
    text_lower = text.lower()
    words = query.lower().split()

    for word in words:
        idx = text_lower.find(word)
        if idx != -1:
            start = max(0, idx - window)
            end = min(len(text), idx + window)
            return "..." + text[start:end].replace("\n", " ") + "..."

    return text[:window] + "..."

