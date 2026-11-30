"""Text extraction and extractive summarization for PDF and Word documents.

Can be used as a library (see app.py) or from the command line:

    python summarize_file.py path/to/document.pdf [number_of_sentences]
"""

import re
import sys
from heapq import nlargest

import nltk  # type: ignore
import PyPDF2
from docx import Document  # type: ignore
from nltk.probability import FreqDist  # type: ignore
from nltk.tokenize import sent_tokenize, word_tokenize  # type: ignore

SUPPORTED_EXTENSIONS = (".pdf", ".docx")

# Download the sentence tokenizer data once, quietly
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)


def split_sentences(text):
    """Split text into sentences with NLTK, or a simple regex if NLTK data is missing."""
    try:
        return sent_tokenize(text)
    except LookupError:
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def split_words(text):
    """Lower-cased alphanumeric words, with a regex fallback if NLTK data is missing."""
    try:
        words = word_tokenize(text.lower())
    except LookupError:
        words = re.findall(r"\w+", text.lower())
    return [w for w in words if w.isalnum()]


class SummarizerError(Exception):
    """Raised when a document cannot be read or summarized."""


def extract_text_from_pdf(source):
    """Extract text from a PDF. `source` can be a file path or a binary file object."""
    try:
        reader = PyPDF2.PdfReader(source)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    except Exception as e:
        raise SummarizerError(f"Could not read PDF: {e}") from e


def extract_text_from_docx(source):
    """Extract text from a DOCX. `source` can be a file path or a binary file object."""
    try:
        doc = Document(source)
        return "\n".join(para.text for para in doc.paragraphs)
    except Exception as e:
        raise SummarizerError(f"Could not read Word document: {e}") from e


def extract_text(source, filename):
    """Pick the right extractor from the file extension."""
    name = filename.lower()
    if name.endswith(".pdf"):
        return extract_text_from_pdf(source)
    if name.endswith(".docx"):
        return extract_text_from_docx(source)
    raise SummarizerError("Unsupported file format. Please upload a PDF or DOCX file.")


def summarize_text(text, num_sentences=3):
    """Return the `num_sentences` highest-scoring sentences, in their original order.

    Each sentence is scored by the frequency of the words it contains. Stopwords are
    not removed, so the same scoring works for English and Turkish text.
    """
    sentences = split_sentences(text)
    if not sentences:
        raise SummarizerError("No readable text was found in the document.")

    words = split_words(text)
    freq = FreqDist(words)

    sentence_scores = {}
    for index, sentence in enumerate(sentences):
        sentence_words = set(split_words(sentence))
        score = sum(freq[w] for w in sentence_words)
        if score:
            sentence_scores[index] = score

    if not sentence_scores:
        raise SummarizerError("Failed to generate a summary for this document.")

    top_indices = nlargest(num_sentences, sentence_scores, key=sentence_scores.get)
    return " ".join(sentences[i] for i in sorted(top_indices))


def summarize_file(source, filename, num_sentences=3):
    """Extract text from a PDF/DOCX and summarize it."""
    text = extract_text(source, filename)
    return summarize_text(text, num_sentences)


def main():
    """Command-line entry point."""
    sys.stdout.reconfigure(encoding="utf-8")

    if len(sys.argv) not in (2, 3):
        print("Usage: python summarize_file.py <file_path> [number_of_sentences]", file=sys.stderr)
        sys.exit(1)

    file_path = sys.argv[1]
    num_sentences = int(sys.argv[2]) if len(sys.argv) == 3 else 3

    try:
        print(summarize_file(file_path, file_path, num_sentences))
    except SummarizerError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
