'''
semantic chunking.py
This is a prod level chunking module that uses semantic similarity to chunk documents into smaller sections. It uses the OpenAI embeddings API to generate embeddings for each section and then uses cosine similarity to group similar sections together.
This is what it looks like in real company use cases. It is a more advanced version of the structural chunking module that uses headings to chunk documents. It is more robust and can handle documents that do not have headings or have inconsistent headings. It is also more flexible and can be used to chunk documents into any number of sections based on semantic similarity.
Real project-like example: A company has a large document that contains information about their products and pricing. The document is structured with headings and subheadings, but the headings are not consistent and some sections do not have headings. The company wants to chunk the document into smaller sections based on semantic similarity so that they can easily find relevant information.

'''

from collections import Counter, defaultdict
from typing import List, Dict, Tuple
from math import sqrt
import re
import sys
from pathlib import Path

#logging
import logging  

logger = logging.getLogger(__name__)
# logging with level INFO
logger.setLevel(logging.INFO)


#root and sys path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FALLBACK = """
Advanced chunking means splitting a document into smaller pieces, called chunks, so an AI system can find the right information and keep enough of the surrounding text to understand it.
1. Chunk size — How much text goes into each piece. Small chunks can make specific details easier to find. Larger chunks keep more related information together.
2. Structure-aware chunking — Split using the document’s headings, paragraphs, lists, and tables. Keep related parts together, such as a heading and the text it describes.
3. Recursive chunking — Try splitting at large breaks first. If a piece is still too long, split it at smaller breaks, such as paragraphs and then sentences.
4. Semantic chunking — Split where the topic changes. “Semantic” means related to meaning.
5. Overlap — Repeat a small amount of text in two neighboring chunks. This helps when an important idea crosses the split. Too much overlap can make search return nearly identical pieces.
6. Parent-child chunking — Search smaller pieces (children). When one matches, give the AI its larger section (the parent) so it can read the surrounding information.
7. Metadata — Extra details stored with each chunk, such as the document name, page number, or section title. These details help the system show where the information came from.
"""


def words(str: str) -> Counter:
    """Return a list of words in the string, ignoring punctuation and case.
       COnvert text to lower case and find alphabetic words using regex. Return a Counter object with the word counts. 
       return COunter object with the word counts.
    """
    # Convert text to lower case
    str = str.lower()
    # Find all words using regex
    word_list = re.findall(r'\b[a-z]+\b', str)
    # Return a Counter object with the word counts
    return Counter(word_list)

def cosine_similarity(vec1: Counter, vec2: Counter) -> float:
    """
    Compute the cosine similarity between two vectors represented as Counters.
    Args:
        vec1: A Counter representing the first vector.
        vec2: A Counter representing the second vector.
        return: The cosine similarity between the two vectors.
        This will be used to compare the semantic similarity between two chunks of text.
        """
    #step 1: Compute the dot product of the two vectors
    intersection = set(vec1.keys()) & set(vec2.keys())
    dot_product = sum(vec1[x] * vec2[x] for x in intersection)
    











































































































































