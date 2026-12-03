import json
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from .analyze_sentiment import run_sentiment_analysis
    from .clustering import find_best_k, package_cluster_info
    from .embeddings import create_embeddings
    from .keyword_extraction import extract_keywords
    from .preprocessing import preprocess_data
except ImportError:
    from analyze_sentiment import run_sentiment_analysis
    from clustering import find_best_k, package_cluster_info
    from embeddings import create_embeddings
    from keyword_extraction import extract_keywords
    from preprocessing import preprocess_data

def run_pipeline(mode, processed_data, articles):

    if mode=='clusters':
        
        # create sentence transformer embeddings
        embeddings = create_embeddings(processed_data)

        # create clusters using k-means
        # will determine a better algorithm to determine how to decide preset number of clusters
        # using three for now to work with the mock data
        _, labels = find_best_k(embeddings)

        # discarding clusters for keyword extraction if not sufficient data for extraction
        cluster_labels, counts = np.unique(labels, return_counts=True)
        min_cluster_size = 100 # at least 100 docs in each cluster
        valid_labels = [
            label for label, count in zip(cluster_labels, counts)
            if count >= min_cluster_size
        ]

        # performing the keyword extraction using yake
        clustered_keywords = extract_keywords(labels, valid_labels, processed_data)

        cluster_info = package_cluster_info(labels, articles, clustered_keywords, valid_labels)

        return cluster_info

    
    if mode=='articles':
        sentiment_results = run_sentiment_analysis(articles)

        return sentiment_results



def analyze_articles(articles):
    """Run the ML pipeline on article dictionaries and return its results."""
    if not articles:
        raise ValueError("articles must be a non-empty list")

    prepared_articles = []
    article_text = []

    for index, article in enumerate(articles):
        if not isinstance(article, dict):
            raise ValueError("each article must be a dictionary")

        text = article.get("cleaned_text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("each article must include non-empty cleaned_text")

        prepared_article = article.copy()
        prepared_article.setdefault("id", index)
        prepared_articles.append(prepared_article)
        article_text.append(text)

    processed_text = preprocess_data(article_text)

    for article, text in zip(prepared_articles, processed_text):
        article["cleaned_text"] = text

    results = {}
    thread_modes = ['clusters', 'articles']

    with ThreadPoolExecutor(max_workers=2) as exe:
        future_to_id = {
            exe.submit(run_pipeline, mode, processed_text, prepared_articles) : mode
            for mode in thread_modes
        }

    for future in as_completed(future_to_id):
        mode = future_to_id[future]
        result = future.result()
        results[mode] = result

    return results


def load_dev_test_articles():
    data_path = Path(__file__).parents[1] / "political_leaning_21_text_only.json"
    with data_path.open("r", encoding="utf-8") as file:
        documents = json.load(file)

    return [
        {
            "id": document.get("id", index),
            "title": document.get("title", ""),
            "cleaned_text": document["text"],
        }
        for index, document in enumerate(documents)
    ]


def main():
    ml_results = analyze_articles(load_dev_test_articles())

    for article_result in ml_results["articles"]:
        print(article_result)



if __name__ == "__main__":
    main()
