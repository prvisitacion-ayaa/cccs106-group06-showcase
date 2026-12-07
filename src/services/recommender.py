"""Academic Resource Recommendation: TF-IDF vectors compared by cosine similarity."""

from collections.abc import Sequence
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from data.models import Note


def note_document(note: Note) -> str:
    """Build the searchable text of a note. Title, subject and topic are repeated so that
    a match there counts for more than a match deep inside the body."""
    heading = f"{note.title} {note.subject} {note.topic} {note.keywords}"
    return f"{heading} {heading} {note.course} {note.description} {note.content} {note.file_name}"


def relevance_label(score: float) -> str:
    """Translate a cosine similarity into the label shown to students."""
    if score >= 0.35:
        return "Most Relevant"
    if score >= 0.15:
        return "Relevant"
    return "Related Resource"


@dataclass(frozen=True)
class Match:
    """One ranked document: its id, cosine score and the query terms that drove the score."""

    doc_id: int
    score: float
    terms: tuple[str, ...]


class Recommender:
    """Ranks documents by textual relevance to a query."""

    def rank_with_terms(
        self, query: str, documents: Sequence[tuple[int, str]], max_terms: int = 3
    ) -> list[Match]:
        """Like ``rank`` but also names the terms shared by the query and each document.

        The shared terms are the ones with the largest product of query weight and document
        weight, i.e. the terms that contributed most to the cosine similarity.
        """
        if not query.strip() or not documents:
            return []
        vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True, ngram_range=(1, 2))
        try:
            matrix = vectorizer.fit_transform([text for _, text in documents])
        except ValueError:
            return []
        query_vector = vectorizer.transform([query])
        scores = cosine_similarity(query_vector, matrix).ravel()
        names = vectorizer.get_feature_names_out()
        query_row = query_vector.toarray().ravel()
        matches: list[Match] = []
        for index, ((doc_id, _), score) in enumerate(zip(documents, scores, strict=True)):
            if score <= 0:
                continue
            contribution = query_row * matrix[index].toarray().ravel()
            order = sorted(
                (i for i in range(len(contribution)) if contribution[i] > 0),
                key=lambda i: (-contribution[i], names[i]),
            )
            terms = _distinct_terms([str(names[i]) for i in order], max_terms)
            matches.append(Match(doc_id, float(score), terms))
        return sorted(matches, key=lambda m: (-m.score, m.doc_id))

    def rank(self, query: str, documents: Sequence[tuple[int, str]]) -> list[tuple[int, float]]:
        """Return [(document id, cosine score)] for documents with score > 0, best first.

        ``documents`` is a list of (id, text). A query made only of stop words, or an empty
        corpus, gives an empty list instead of an error.
        """
        if not query.strip() or not documents:
            return []
        vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True, ngram_range=(1, 2))
        try:
            matrix = vectorizer.fit_transform([text for _, text in documents])
        except ValueError:  # the corpus has no usable words
            return []
        query_vector = vectorizer.transform([query])
        scores = cosine_similarity(query_vector, matrix).ravel()
        ranked = [
            (doc_id, float(s)) for (doc_id, _), s in zip(documents, scores, strict=True) if s > 0
        ]
        return sorted(ranked, key=lambda pair: (-pair[1], pair[0]))


def _distinct_terms(candidates: list[str], limit: int) -> tuple[str, ...]:
    """Drop a single word when a longer phrase containing it is already chosen."""
    chosen: list[str] = []
    for term in candidates:
        if any(term in other.split() for other in chosen):
            continue
        chosen = [c for c in chosen if c not in term.split()]
        chosen.append(term)
        if len(chosen) == limit:
            break
    return tuple(chosen)
