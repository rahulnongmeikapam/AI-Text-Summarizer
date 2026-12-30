
import re
from functools import lru_cache

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


# --------------------------------
# 1. MODEL CONFIGURATION
# --------------------------------

MODEL_NAME = "sshleifer/distilbart-cnn-12-6"

CHUNK_SIZE = 350
CHUNK_OVERLAP = 50
PARAGRAPH_CHUNK_SIZE = 70
MAX_INPUT_LENGTH = 900


# --------------------------------
# 2. SUMMARY LENGTH SETTINGS
# --------------------------------

LENGTH_SETTINGS = {
    "Short": {
        "min_length": 30,
        "max_length": 65,
        "length_penalty": 1.0
    },

    "Medium": {
        "min_length": 50,
        "max_length": 110,
        "length_penalty": 1.5
    },

    "Detailed": {
        "min_length": 75,
        "max_length": 160,
        "length_penalty": 2.0
    }
}


# --------------------------------
# 3. LOAD AND CACHE MODEL
# --------------------------------

@lru_cache(maxsize=1)
def load_model():

    print("Loading AI summarization model...")

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME
    )

    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL_NAME,
        use_safetensors=True
    )

    model.to("cpu")
    model.eval()

    model.generation_config.forced_bos_token_id = 0

    print("Model loaded successfully!")

    return tokenizer, model


# --------------------------------
# 4. CLEAN INPUT TEXT
# --------------------------------

def clean_text(text):

    if not isinstance(text, str):

        raise ValueError(
            "Input must be text."
        )

    text = text.replace("\x00", " ")

    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


# --------------------------------
# 5. CLEAN GENERATED SUMMARY
# --------------------------------

def clean_summary(summary):

    summary = summary.strip()

    summary = re.sub(
        r"\s+([.,!?;:])",
        r"\1",
        summary
    )

    summary = re.sub(
        r"\s+",
        " ",
        summary
    )

    if summary and summary[-1] not in ".!?":

        last_sentence = max(
            summary.rfind("."),
            summary.rfind("!"),
            summary.rfind("?")
        )

        if last_sentence >= 0:

            summary = summary[:last_sentence + 1]

        else:

            summary = summary.rstrip(" ,;:")

            if summary:
                summary += "."

    return summary.strip()


# --------------------------------
# 6. DETECT DOCUMENT HEADINGS
# --------------------------------

def is_heading(line):

    line = line.strip()

    if not line:
        return False

    if len(line) > 80:
        return False

    if len(line.split()) > 10:
        return False

    if line[-1] in ".!?;,":
        return False

    # Detect numbered headings.
    numbered_heading = re.match(
        r"^\d+(\.\d+)*[\s.)-]+[A-Z]",
        line
    )

    if numbered_heading:
        return True

    # Detect uppercase headings.
    has_letters = any(
        character.isalpha()
        for character in line
    )

    if has_letters and line.isupper():
        return True

    return False


def split_into_sections(text):

    lines = text.splitlines()

    sections = []

    current_heading = None
    current_content = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Ignore PDF page markers.
        if re.match(
            r"^\[Page \d+\]$",
            line,
            re.IGNORECASE
        ):
            continue

        if is_heading(line):

            if current_content:

                sections.append({
                    "heading": current_heading,
                    "content": " ".join(current_content)
                })

            current_heading = line

            current_content = []

        else:

            current_content.append(line)

    if current_content:

        sections.append({
            "heading": current_heading,
            "content": " ".join(current_content)
        })

    # Only use section-aware processing when
    # actual headings were detected.
    headings_found = any(
        section["heading"] is not None
        for section in sections
    )

    if headings_found:
        return sections

    return []


# --------------------------------
# 7. SPLIT TEXT INTO SMALL CHUNKS
# --------------------------------

def split_into_chunks(text, tokenizer):

    text = clean_text(text)

    if not text:
        return []

    sentences = re.split(
        r'(?<=[.!?])\s+|\n+',
        text
    )

    chunks = []

    current_sentences = []

    current_tokens = 0

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        sentence_tokens = len(
            tokenizer.encode(
                sentence,
                add_special_tokens=False
            )
        )

        # Handle unusually long sentences.
        if sentence_tokens > CHUNK_SIZE:

            if current_sentences:

                chunks.append(
                    " ".join(current_sentences)
                )

                current_sentences = []

                current_tokens = 0

            token_ids = tokenizer.encode(
                sentence,
                add_special_tokens=False
            )

            for start in range(
                0,
                len(token_ids),
                CHUNK_SIZE
            ):

                chunk_ids = token_ids[
                    start:start + CHUNK_SIZE
                ]

                chunk_text = tokenizer.decode(
                    chunk_ids,
                    skip_special_tokens=True
                )

                if chunk_text.strip():
                    chunks.append(chunk_text)

            continue

        if current_tokens + sentence_tokens > CHUNK_SIZE:

            if current_sentences:

                chunks.append(
                    " ".join(current_sentences)
                )

            # Keep some previous context.
            overlap_sentences = []

            overlap_tokens = 0

            for previous in reversed(current_sentences):

                previous_tokens = len(
                    tokenizer.encode(
                        previous,
                        add_special_tokens=False
                    )
                )

                if (
                    overlap_tokens + previous_tokens
                    > CHUNK_OVERLAP
                ):
                    break

                overlap_sentences.insert(
                    0,
                    previous
                )

                overlap_tokens += previous_tokens

            current_sentences = overlap_sentences

            current_tokens = overlap_tokens

        current_sentences.append(sentence)

        current_tokens += sentence_tokens

    if current_sentences:

        chunks.append(
            " ".join(current_sentences)
        )

    return chunks


# --------------------------------
# 8. PREPARE DOCUMENT FOR SUMMARIZATION
# --------------------------------

def split_into_paragraph_chunks(text, tokenizer):

    text = clean_text(text)

    if not text:
        return []

    # Separate paragraphs using blank lines.
    paragraphs = re.split(r"\n+", text)

    paragraph_chunks = []

    current_paragraphs = []
    current_tokens = 0

    for paragraph in paragraphs:

        paragraph = " ".join(paragraph.split())

        if not paragraph:
            continue

        paragraph_token_count = len(
            tokenizer.encode(
                paragraph,
                add_special_tokens=False
            )
        )

        # Handle unusually long paragraphs separately.
        if paragraph_token_count > PARAGRAPH_CHUNK_SIZE:

            if current_paragraphs:

                paragraph_chunks.append(
                    " ".join(current_paragraphs)
                )

                current_paragraphs = []
                current_tokens = 0

            long_chunks = split_into_chunks(
                paragraph,
                tokenizer
            )

            paragraph_chunks.extend(long_chunks)

            continue

        # Start a new chunk if the current one is too large.
        if (
            current_tokens + paragraph_token_count
            > PARAGRAPH_CHUNK_SIZE
        ):

            if current_paragraphs:

                paragraph_chunks.append(
                    " ".join(current_paragraphs)
                )

            current_paragraphs = []
            current_tokens = 0

        current_paragraphs.append(paragraph)

        current_tokens += paragraph_token_count

    # Add remaining paragraphs.
    if current_paragraphs:

        paragraph_chunks.append(
            " ".join(current_paragraphs)
        )

    return paragraph_chunks


def prepare_document(text, tokenizer):

    sections = split_into_sections(text)

    document_chunks = []

    if sections:

        print(
            f"Detected {len(sections)} document sections."
        )

        for section in sections:

            heading = section["heading"]

            content = section["content"]

            chunks = split_into_chunks(
                content,
                tokenizer
            )

            for chunk in chunks:

                document_chunks.append({
                    "heading": heading,
                    "text": chunk
                })

    else:

        print(
            "No clear headings detected. "
            "Using paragraph-aware chunking."
        )

        chunks = split_into_paragraph_chunks(
            text,
            tokenizer
        )

        for chunk in chunks:

            document_chunks.append({
                "heading": None,
                "text": chunk
            })

    return document_chunks



# --------------------------------
# 9. GENERATE ONE SUMMARY
# --------------------------------

def generate_single_summary(
    text,
    tokenizer,
    model,
    summary_length="Medium"
):

    settings = LENGTH_SETTINGS.get(
        summary_length,
        LENGTH_SETTINGS["Medium"]
    )

    text = clean_text(text)

    if not text:
        return ""

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=MAX_INPUT_LENGTH
    )

    input_length = inputs["input_ids"].shape[1]

    if input_length < 10:
        raise ValueError(
            "The text is too short to generate a meaningful summary."
        )

    max_length = min(
        settings["max_length"],
        input_length - 2
    )

    min_length = min(
        settings["min_length"],
        max(10, max_length - 15)
    )

    with torch.inference_mode():

        summary_ids = model.generate(
            inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            min_length=min_length,
            max_length=max_length,
            num_beams=4,
            length_penalty=settings["length_penalty"],
            no_repeat_ngram_size=3,
            early_stopping=True,
            forced_bos_token_id=0
        )

    summary = tokenizer.decode(
        summary_ids[0],
        skip_special_tokens=True
    )

    return clean_summary(summary)



# --------------------------------
# 10. SOURCE-BASED SENTENCE SELECTION
# --------------------------------

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but",
    "is", "are", "was", "were", "be", "been",
    "being", "to", "of", "in", "on", "at",
    "for", "from", "by", "with", "about",
    "as", "into", "through", "during", "after",
    "before", "between", "under", "over",
    "it", "its", "this", "that", "these",
    "those", "they", "them", "their",
    "he", "she", "we", "you", "i",
    "can", "could", "will", "would",
    "should", "may", "might", "must",
    "have", "has", "had", "do", "does",
    "did", "not", "also", "such", "than",
    "then", "there", "here", "which",
    "who", "what", "when", "where",
    "how", "while", "if", "because",
    "however", "therefore"
}


def get_content_words(text):

    words = re.findall(
        r"\b[a-zA-Z]{3,}\b",
        text.lower()
    )

    return {
        word for word in words
        if word not in STOP_WORDS
    }


def split_source_sentences(text):

    # Normalize line breaks without losing sentence boundaries.
    text = re.sub(r"\s+", " ", text).strip()

    sentences = re.split(
        r'(?<=[.!?])\s+',
        text
    )

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.split()) >= 5
    ]


def calculate_relevance(sentence, ai_summary):

    sentence_words = get_content_words(sentence)

    summary_words = get_content_words(ai_summary)

    if not sentence_words or not summary_words:
        return 0

    common_words = sentence_words.intersection(
        summary_words
    )

    # Prefer sentences that contain important concepts
    # identified by the AI model.
    return len(common_words) / len(sentence_words)


# --------------------------------
# 11. SUMMARY LENGTH CONTROL
# --------------------------------

def get_word_budget(original_word_count, summary_length):

    settings = {
        "Short": {
            "minimum": 30,
            "maximum": 100,
            "ratio": 0.18
        },

        "Medium": {
            "minimum": 50,
            "maximum": 150,
            "ratio": 0.25
        },

        "Detailed": {
            "minimum": 75,
            "maximum": 220,
            "ratio": 0.35
        }
    }

    selected = settings[summary_length]

    budget = int(
        original_word_count * selected["ratio"]
    )

    return max(
        selected["minimum"],
        min(budget, selected["maximum"])
    )




# --------------------------------
# 12. HYBRID SUMMARY COMBINATION
# --------------------------------

def calculate_position_score(position, total_sentences):
    """
    Give slightly higher priority to sentences
    near the beginning and end of a section.
    """

    if total_sentences <= 1:
        return 1.0

    distance_from_edge = min(
        position,
        total_sentences - 1 - position
    )

    maximum_distance = total_sentences / 2

    return 1.0 - (
        distance_from_edge / maximum_distance
    )


def calculate_topic_diversity(sentence, selected_sentences):
    """
    Reward sentences that introduce different information.
    """

    sentence_words = get_content_words(sentence)

    if not sentence_words or not selected_sentences:
        return 1.0

    maximum_similarity = 0.0

    for selected_sentence in selected_sentences:

        selected_words = get_content_words(
            selected_sentence
        )

        if not selected_words:
            continue

        intersection = sentence_words.intersection(
            selected_words
        )

        union = sentence_words.union(
            selected_words
        )

        similarity = len(intersection) / len(union)

        maximum_similarity = max(
            maximum_similarity,
            similarity
        )

    return 1.0 - maximum_similarity


def calculate_final_score(
    candidate,
    selected_sentences
):
    """
    Combine AI relevance, position importance
    and topic diversity.
    """

    relevance_score = candidate["relevance"]

    position_score = candidate["position_score"]

    diversity_score = calculate_topic_diversity(
        candidate["sentence"],
        selected_sentences
    )

    final_score = (
        0.50 * relevance_score
        + 0.25 * position_score
        + 0.25 * diversity_score
    )

    return final_score


def combine_summaries(summary_items, word_budget):

    candidates = []

    seen_sentences = set()

    # --------------------------------
    # 1. COLLECT SOURCE SENTENCES
    # --------------------------------

    for chunk_index, item in enumerate(summary_items):

        source_sentences = split_source_sentences(
            item["source_text"]
        )

        ai_summary = item["ai_summary"]

        total_sentences = len(source_sentences)

        for position, sentence in enumerate(source_sentences):

            normalized = re.sub(
                r"\W+",
                "",
                sentence.lower()
            )

            if not normalized or normalized in seen_sentences:
                continue

            seen_sentences.add(normalized)

            relevance_score = calculate_relevance(
                sentence,
                ai_summary
            )

            position_score = calculate_position_score(
                position,
                total_sentences
            )

            candidates.append({
                "chunk_index": chunk_index,
                "position": position,
                "heading": item["heading"],
                "sentence": sentence,
                "relevance": relevance_score,
                "position_score": position_score
            })

    # --------------------------------
    # 2. INITIALIZE SELECTION
    # --------------------------------

    selected = {
        index: []
        for index in range(len(summary_items))
    }

    used_sentences = set()
    used_words = 0
    added_headings = set()

    def add_sentence(candidate):

        nonlocal used_words

        index = candidate["chunk_index"]
        sentence = candidate["sentence"]
        heading = candidate["heading"]

        normalized = re.sub(
            r"\W+",
            "",
            sentence.lower()
        )

        if normalized in used_sentences:
            return False

        sentence_cost = len(sentence.split())

        heading_cost = 0

        if heading and heading not in added_headings:
            heading_cost = len(heading.split())

        total_cost = sentence_cost + heading_cost

        if used_words + total_cost > word_budget:
            return False

        selected[index].append(candidate)

        used_sentences.add(normalized)

        used_words += total_cost

        if heading:
            added_headings.add(heading)

        return True

    # --------------------------------
    # 3. FIRST PASS: REPRESENT EACH CHUNK
    # --------------------------------

    for index in range(len(summary_items)):

        chunk_candidates = [
            candidate
            for candidate in candidates
            if candidate["chunk_index"] == index
        ]

        if not chunk_candidates:
            continue

        for candidate in chunk_candidates:

            candidate["initial_score"] = calculate_final_score(
                candidate,
                []
            )

        chunk_candidates.sort(
            key=lambda item: item["initial_score"],
            reverse=True
        )

        for candidate in chunk_candidates:

            if add_sentence(candidate):
                break

    # --------------------------------
    # 4. SECOND PASS: ADD DIVERSE SENTENCES
    # --------------------------------

    remaining_candidates = [
        candidate
        for candidate in candidates
        if re.sub(
            r"\W+",
            "",
            candidate["sentence"].lower()
        ) not in used_sentences
    ]

    while remaining_candidates:

        selected_sentences = [
            candidate["sentence"]
            for chunk_candidates in selected.values()
            for candidate in chunk_candidates
        ]

        best_candidate = None
        best_score = -1

        for candidate in remaining_candidates:

            score = calculate_final_score(
                candidate,
                selected_sentences
            )

            if score > best_score:
                best_score = score
                best_candidate = candidate

        if best_candidate is None:
            break

        added = add_sentence(best_candidate)

        remaining_candidates.remove(best_candidate)

        if not added:
            continue

    
    # --------------------------------
    # 5. RECONSTRUCT IN ORIGINAL ORDER
    # --------------------------------

    final_parts = []

    displayed_headings = set()

    for index, item in enumerate(summary_items):

        chunk_candidates = sorted(
            selected[index],
            key=lambda candidate: candidate["position"]
        )

        if not chunk_candidates:
            continue

        heading = item["heading"]

        if heading and heading not in displayed_headings:

            final_parts.append(
                f"**{heading}**"
            )

            displayed_headings.add(heading)

        sentences = [
            candidate["sentence"]
            for candidate in chunk_candidates
        ]

        final_parts.append(
            " ".join(sentences)
        )

    return "\n\n".join(final_parts).strip()





# --------------------------------
# 13. MAIN SUMMARIZATION FUNCTION
# --------------------------------

def summarize_text(
    text,
    summary_length="Medium"
):

    text = clean_text(text)

    if not text:

        raise ValueError(
            "Please enter some text."
        )

    if len(text.split()) < 20:

        raise ValueError(
            "Please provide at least 20 words for summarization."
        )

    if summary_length not in LENGTH_SETTINGS:

        summary_length = "Medium"

    tokenizer, model = load_model()

    document_chunks = prepare_document(
        text,
        tokenizer
    )

    if not document_chunks:

        raise ValueError(
            "Unable to find readable text to summarize."
        )

    print(
        f"Total chunks created: {len(document_chunks)}"
    )

    summary_items = []

    for index, item in enumerate(document_chunks):

        print(
            f"Summarizing chunk {index + 1} "
            f"of {len(document_chunks)}..."
        )

        generated_summary = generate_single_summary(
            item["text"],
            tokenizer,
            model,
            summary_length
        )

        summary_items.append({
            "heading": item["heading"],
            "source_text": item["text"],
            "ai_summary": generated_summary
        })

    word_budget = get_word_budget(
        len(text.split()),
        summary_length
    )

    print(
        f"Final summary word budget: {word_budget}"
    )

    print(
        "Selecting relevant sentences from original text..."
    )

    final_summary = combine_summaries(
        summary_items,
        word_budget
    )

    if not final_summary:

        raise ValueError(
            "Unable to generate a summary from the provided text."
        )

    return final_summary


