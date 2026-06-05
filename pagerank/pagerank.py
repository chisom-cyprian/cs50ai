import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    pages = dict()
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )
    return pages


def transition_model(corpus, page, damping_factor):
    num_pages = len(corpus)
    distribution = {}
    links = corpus[page]

    if links:
        for p in corpus:
            distribution[p] = (1 - damping_factor) / num_pages
        for link in links:
            distribution[link] += damping_factor / len(links)
    else:
        # No outgoing links: treat as linking to every page equally
        for p in corpus:
            distribution[p] = 1 / num_pages

    return distribution


def sample_pagerank(corpus, damping_factor, n):
    counts = {page: 0 for page in corpus}

    current = random.choice(list(corpus.keys()))
    counts[current] += 1

    for _ in range(n - 1):
        model = transition_model(corpus, current, damping_factor)
        pages = list(model.keys())
        weights = [model[p] for p in pages]
        current = random.choices(pages, weights=weights)[0]
        counts[current] += 1

    return {page: counts[page] / n for page in counts}


def iterate_pagerank(corpus, damping_factor):
    num_pages = len(corpus)
    ranks = {page: 1 / num_pages for page in corpus}

    # Pages with no links are treated as linking to all pages
    no_links = {page for page in corpus if not corpus[page]}

    while True:
        new_ranks = {}
        for page in corpus:
            link_sum = sum(
                ranks[i] / len(corpus[i])
                for i in corpus
                if page in corpus[i]
            )
            link_sum += sum(
                ranks[i] / num_pages
                for i in no_links
            )
            new_ranks[page] = (1 - damping_factor) / num_pages + damping_factor * link_sum

        if all(abs(new_ranks[p] - ranks[p]) < 0.001 for p in ranks):
            break
        ranks = new_ranks

    return ranks


if __name__ == "__main__":
    main()