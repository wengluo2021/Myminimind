import argparse
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path


DEFAULT_KNOWLEDGE = (
    Path(__file__).resolve().parents[1] / 'data/interview/processed/knowledge.jsonl'
)
WORD_PATTERN = re.compile(r'[a-z0-9]+|[\u3400-\u9fff]+')
CODE_PATTERN = re.compile(r'[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*|-[a-z][a-z0-9_]*|\[[0-9:]+\])*')
HAN_PATTERN = re.compile(r'[\u3400-\u9fff]')


def keywords(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    result = set()
    for word in WORD_PATTERN.findall(text):
        if len(word) > 1 and '\u3400' <= word[0] <= '\u9fff':
            result.update(word[i:i + 2] for i in range(len(word) - 1))
        else:
            result.add(word)
    return result


def search(path, query, limit):
    return [card for _, card in ranked_cards(path, query, limit)]


def ranked_cards(path, query, limit):
    query = unicodedata.normalize('NFKC', query).casefold()
    query_terms = keywords(query)
    query_code = set(CODE_PATTERN.findall(query))
    with path.open(encoding='utf-8') as source:
        approved = [card for card in map(json.loads, source) if card['review_status'] == 'approved']

    index = [(card, keywords(card['title']), keywords(card['text'])) for card in approved]
    frequency = Counter(term for _, title, text in index for term in title | text)
    scores = []
    for card, title, text in index:
        matches = query_terms & (title | text)
        if matches:
            score = sum(
                (1 + (term in title)) * math.log1p(len(index) / frequency[term])
                for term in sorted(matches)
            )
        else:
            score = 0.0
        # Curated terminology supplements token overlap without using question IDs.
        aliases = {unicodedata.normalize('NFKC', alias).casefold()
                   for alias in card.get('search_aliases', [])}
        for normalized in aliases:
            if HAN_PATTERN.search(normalized):
                matched = normalized in query
            else:
                matched = normalized in query_code
            if matched:
                score += 9
        if score:
            scores.append((score, card))
    scores.sort(key=lambda hit: (-hit[0], hit[1]['id']))
    return scores[:limit]


def main():
    parser = argparse.ArgumentParser(description='Search approved interview knowledge cards.')
    parser.add_argument('query', help='Keywords or a natural-language question')
    parser.add_argument('--input', type=Path, default=DEFAULT_KNOWLEDGE, help='Knowledge JSONL file')
    parser.add_argument('--top-k', type=int, default=3, help='Maximum number of cards to return')
    args = parser.parse_args()
    if args.top_k < 1:
        parser.error('--top-k must be at least 1')
    if not keywords(args.query):
        parser.error('query must contain searchable text')
    print(json.dumps(search(args.input, args.query, args.top_k), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
