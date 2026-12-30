
import re
from io import BytesIO

import streamlit as st

from summarizer import summarize_text
from pdf_utils import extract_text_from_pdf


# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AI Text Summarizer",
    page_icon="📝",
    layout="wide"
)


# --------------------------------
# 2. SESSION STATE INITIALIZATION
# --------------------------------

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "summary_input" not in st.session_state:
    st.session_state.summary_input = ""

if "summary_source" not in st.session_state:
    st.session_state.summary_source = ""

if "summary_length" not in st.session_state:
    st.session_state.summary_length = ""

if "summary_style" not in st.session_state:
    st.session_state.summary_style = ""


# --------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------


def format_summary_as_bullets(summary):
    """
    Convert summaries into Markdown bullet points while preserving
    section headings and common CV-style separators.
    """

    summary = re.sub(r"\s+([,.!?;:])", r"\1", summary.strip())
    blocks = re.split(r"\n\s*\n", summary)
    formatted_blocks = []

    for block_index, block in enumerate(blocks):

        block = block.strip()

        if not block:
            continue

        heading_match = re.fullmatch(r"\*\*(.+?)\*\*", block)

        if heading_match:
            formatted_blocks.append(
                f"**{heading_match.group(1).strip()}**"
            )
            continue

        # Keep a likely CV name/contact line as normal text.
        if block_index == 0 and "@" in block and "|" in block:
            formatted_blocks.append(block)
            continue

        block = re.sub(r"(?m)^\s*[-*•]\s*", "", block)

        # Split inline CV bullets and normal sentences.
        items = [
            item.strip()
            for item in re.split(r"\s*•\s*", block)
            if item.strip()
        ]

        bullet_points = []

        for item in items:
            item = re.sub(r"\s+", " ", item).strip()

            sentences = re.split(
                r'(?<=[.!?])\s+(?=[A-Z0-9“"])',
                item
            )

            for sentence in sentences:
                sentence = sentence.strip()

                if sentence:
                    bullet_points.append(f"- {sentence}")

        if bullet_points:
            formatted_blocks.append("\n".join(bullet_points))

    return "\n\n".join(formatted_blocks).strip()


def count_words(text):
    """
    Count words in the provided text.
    """

    return len(text.split())


# --------------------------------
# 4. CUSTOM STYLING
# --------------------------------

st.markdown("""
<style>
    .main-title {
        font-size: 38px;
        font-weight: 700;
        color: #6941C6;
        text-align: center;
    }

    .subtitle {
        text-align: center;
        color: gray;
        font-size: 16px;
        margin-bottom: 30px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------
# 5. APPLICATION HEADER
# --------------------------------

st.markdown(
    '<div class="main-title">📝 AI Text Summarizer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Transform lengthy text into concise, meaningful summaries using AI.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------
# 6. INPUT SOURCE SELECTION
# --------------------------------

st.markdown("### 📄 Choose Your Input")

input_mode = st.radio(
    "Select how you want to provide your content:",
    ["Paste Text", "Upload PDF"],
    horizontal=True
)

input_text = ""
pdf_error = None


# --------------------------------
# 7. TEXT OR PDF INPUT
# --------------------------------

if input_mode == "Paste Text":

    st.markdown("### ✍️ Enter Your Text")

    input_text = st.text_area(
        "Paste your article or text below:",
        placeholder="Start typing or paste your lengthy text here...",
        height=250,
        key="input_text"
    )

else:

    st.markdown("### 📎 Upload Your PDF")

    uploaded_pdf = st.file_uploader(
        "Choose a PDF document",
        type=["pdf"],
        help="Upload a text-based PDF document to summarize."
    )

    if uploaded_pdf is not None:

        try:

            with st.spinner("Extracting text from your PDF..."):

                pdf_stream = BytesIO(uploaded_pdf.getvalue())

                pdf_result = extract_text_from_pdf(pdf_stream)

                input_text = pdf_result["text"]

            st.success(
                "PDF uploaded and text extracted successfully!"
            )

            # Display PDF information.
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Total Pages",
                    pdf_result["total_pages"]
                )

            with col2:
                st.metric(
                    "Pages With Text",
                    pdf_result["pages_with_text"]
                )

            with col3:
                st.metric(
                    "Empty Pages",
                    len(pdf_result["empty_pages"])
                )

            # Display extracted text.
            with st.expander("View Extracted PDF Text"):

                st.text(input_text[:5000])

                if len(input_text) > 5000:
                    st.caption(
                        "Preview limited to the first 5,000 characters."
                    )

            if pdf_result["empty_pages"]:

                st.warning(
                    "No text was extracted from pages: "
                    f"{pdf_result['empty_pages']}"
                )

        except ValueError as error:

            pdf_error = str(error)

        except Exception as error:

            pdf_error = f"Unable to process the PDF: {error}"


# --------------------------------
# 8. ORIGINAL WORD COUNT
# --------------------------------

original_word_count = count_words(input_text)

st.caption(
    f"Original Word Count: {original_word_count} words"
)


# --------------------------------
# 9. SUMMARY SETTINGS
# --------------------------------

st.markdown("### ⚙️ Summary Settings")

col1, col2 = st.columns(2)

with col1:

    summary_length = st.selectbox(
        "Choose Summary Length",
        ["Short", "Medium", "Detailed"]
    )

with col2:

    summary_style = st.selectbox(
        "Summary Style",
        ["Paragraph", "Bullet Points"]
    )

st.write("")


# --------------------------------
# 10. SUMMARY GENERATION
# --------------------------------

summarize_button = st.button(
    "✨ Generate Summary",
    use_container_width=True,
    type="primary"
)

if summarize_button:

    if pdf_error:

        st.warning(pdf_error)

    elif not input_text.strip():

        if input_mode == "Upload PDF":
            st.warning(
                "Please upload a PDF before generating a summary."
            )
        else:
            st.warning(
                "Please enter some text before generating a summary."
            )

    elif original_word_count < 20:

        st.warning(
            "Please provide longer content (at least 20 words)."
        )

    else:

        try:

            with st.spinner(
                "AI is analyzing your content and generating a summary..."
            ):

                generated_summary = summarize_text(
                    input_text,
                    summary_length
                )

            if not generated_summary.strip():

                st.warning(
                    "The model could not generate a summary. "
                    "Please try different input content."
                )

            else:

                # Store the original AI-generated summary.
                st.session_state.summary = generated_summary.strip()

                # Store input and selected settings.
                st.session_state.summary_input = input_text
                st.session_state.summary_source = input_mode
                st.session_state.summary_length = summary_length
                st.session_state.summary_style = summary_style

                st.success(
                    "Summary generated successfully!"
                )

        except ValueError as error:

            st.warning(str(error))

        except Exception as error:

            st.error(
                "An error occurred while generating the summary: "
                f"{error}"
            )


# --------------------------------
# 11. GENERATED SUMMARY SECTION
# --------------------------------

st.divider()

st.markdown("### 📋 Generated Summary")

# Check whether the summary belongs to the current input
# and the currently selected settings.

summary_is_current = (
    st.session_state.summary
    and st.session_state.summary_input == input_text
    and st.session_state.summary_source == input_mode
    and st.session_state.summary_length == summary_length
    and st.session_state.summary_style == summary_style
)

if summary_is_current:

    raw_summary = st.session_state.summary

    # Format summary according to selected style.
    if summary_style == "Bullet Points":

        display_summary = format_summary_as_bullets(raw_summary)

    else:

        display_summary = raw_summary

    summary_word_count = count_words(raw_summary)

    with st.container(border=True):

        # Display formatted summary.
        if summary_style == "Bullet Points":

            st.markdown(display_summary)

        else:

            st.write(display_summary)

        st.divider()

        st.caption(
            f"Summary Word Count: {summary_word_count} words"
        )

        # Calculate text reduction using the raw summary.
        if original_word_count > 0:

            reduction = (
                (original_word_count - summary_word_count)
                / original_word_count
            ) * 100

            st.caption(
                f"Text Reduction: {reduction:.1f}%"
            )

        # Download summary in the selected format.
        st.download_button(
            label="📥 Download Summary",
            data=display_summary,
            file_name="AI_Summary.txt",
            mime="text/plain"
        )

else:

    with st.container(border=True):

        st.write(
            "Your AI-generated summary will appear here."
        )

        st.caption(
            "Generate a new summary to see your selected settings."
        )


# --------------------------------
# 12. FOOTER
# --------------------------------

st.divider()

st.markdown(
    "<center>AI Text Summarizer | Developed using Python and Streamlit</center>",
    unsafe_allow_html=True
)
