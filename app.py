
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

        if block_index == 0 and "@" in block and "|" in block:
            formatted_blocks.append(block)
            continue

        block = re.sub(r"(?m)^\s*[-*•]\s*", "", block)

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
    """Count words in the provided text."""

    return len(text.split())


# --------------------------------
# 4. CUSTOM UI STYLING
# --------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

input, textarea, button {
    font-family: 'Inter', sans-serif !important;
}

/* Main application background */

.stApp {
    background-color: #10111A;
    color: #E8EAF0;
}

/* Main content width and spacing */

.block-container {
    max-width: 1150px;
    padding-top: 2.5rem;
    padding-bottom: 2rem;
}

/* Header */

.hero {
    text-align: center;
    padding: 2.2rem 1rem 2rem 1rem;
    margin-bottom: 1.5rem;
}

.hero-badge {
    display: inline-block;
    background: rgba(124, 92, 255, 0.13);
    color: #B9A7FF;
    border: 1px solid rgba(124, 92, 255, 0.35);
    border-radius: 30px;
    padding: 6px 15px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1px;
    margin-bottom: 15px;
}

.hero-title {
    font-size: 42px;
    font-weight: 800;
    color: #F4F2FF;
    letter-spacing: -1.5px;
    margin-bottom: 10px;
}

.hero-title span {
    color: #9B7BFF;
}

.hero-subtitle {
    color: #A5A7B5;
    font-size: 16px;
    line-height: 1.6;
}

/* Section headings */

.section-heading {
    color: #F0EEFF;
    font-size: 21px;
    font-weight: 700;
    margin-top: 1rem;
    margin-bottom: 0.8rem;
}

.section-description {
    color: #999CAD;
    font-size: 14px;
    margin-bottom: 1rem;
}

/* Input and result containers */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #191A26;
    border: 1px solid #303044;
    border-radius: 14px;
}

/* Text area */

.stTextArea textarea {
    background-color: #12131D !important;
    color: #F0F0F5 !important;
    border: 1px solid #38384E !important;
    border-radius: 10px !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
}

.stTextArea textarea:focus {
    border-color: #8B6CFF !important;
    box-shadow: 0 0 0 1px #8B6CFF !important;
}

/* Select boxes */

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #191A26;
    border-color: #38384E;
    border-radius: 9px;
}

/* Radio buttons */

.stRadio label {
    color: #E5E5EF;
}

/* File uploader */

div[data-testid="stFileUploader"] {
    background-color: #12131D;
    border: 1px dashed #62518F;
    border-radius: 12px;
    padding: 12px;
}

/* Primary button */

.stButton button[kind="primary"] {
    background: linear-gradient(90deg, #7451E8, #956BFF);
    color: white;
    border: none;
    border-radius: 10px;
    height: 48px;
    font-size: 16px;
    font-weight: 650;
    transition: all 0.2s ease;
}

.stButton button[kind="primary"]:hover {
    background: linear-gradient(90deg, #896AFF, #A783FF);
    box-shadow: 0 4px 18px rgba(137, 106, 255, 0.25);
}

/* Download button */

.stDownloadButton button {
    background-color: #252039;
    color: #C8B8FF;
    border: 1px solid #7258C8;
    border-radius: 9px;
    font-weight: 600;
}

.stDownloadButton button:hover {
    border-color: #A58AFF;
    color: white;
}

/* Metrics */

div[data-testid="stMetric"] {
    background-color: #191A26;
    border: 1px solid #303044;
    border-radius: 12px;
    padding: 15px;
}

/* Captions */

.stCaption {
    color: #9294A5;
}

/* Dividers */

hr {
    border-color: #303044;
}

/* Footer */

.footer {
    text-align: center;
    color: #77798A;
    font-size: 13px;
    padding: 15px 0 5px 0;
}

.footer span {
    color: #A78BFA;
    font-weight: 600;
}

/* Responsive title */

@media (max-width: 768px) {

    .hero-title {
        font-size: 32px;
    }

    .hero-subtitle {
        font-size: 14px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# 5. APPLICATION HEADER
# --------------------------------

st.html("""
<div class="hero">

    <div class="hero-badge">
        AI-POWERED DOCUMENT TOOL
    </div>

    <div class="hero-title">
        📝 AI Text <span>Summarizer</span>
    </div>

    <div class="hero-subtitle">
        Transform lengthy documents into concise,
        meaningful summaries in seconds.
    </div>

</div>
""")


# --------------------------------
# 6. INPUT SOURCE SELECTION
# --------------------------------

st.markdown(
    '<div class="section-heading">📄 Choose Your Input</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Select how you would like to provide your content.'
    '</div>',
    unsafe_allow_html=True
)

input_mode = st.radio(
    "Input source",
    ["Paste Text", "Upload PDF"],
    horizontal=True,
    label_visibility="collapsed"
)

input_text = ""
pdf_error = None



# --------------------------------
# 7. TEXT OR PDF INPUT
# --------------------------------

with st.container(border=True):

    if input_mode == "Paste Text":

        st.markdown(
            '<div class="section-heading">✍️ Enter Your Text</div>',
            unsafe_allow_html=True
        )

        input_text = st.text_area(
            "Paste your article or document below:",
            placeholder="Start typing or paste your lengthy text here...",
            height=250,
            key="input_text"
        )

    else:

        st.markdown(
            '<div class="section-heading">📎 Upload Your PDF</div>',
            unsafe_allow_html=True
        )

        uploaded_pdf = st.file_uploader(
            "Choose a PDF document",
            type=["pdf"],
            help="Upload a text-based PDF document to summarize."
        )

        st.caption(
            "Supports text-based PDF documents. "
            "Scanned PDFs and image-only documents are not currently supported."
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

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Total Pages",
                        pdf_result["total_pages"]
                    )

                with col2:
                    st.metric(
                        "Pages Containing Text",
                        pdf_result["pages_with_text"]
                    )

                with col3:
                    st.metric(
                        "Empty Pages",
                        len(pdf_result["empty_pages"])
                    )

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

st.markdown(
    f"""
    <div style="
        color: #A5A7B5;
        font-size: 14px;
        margin-top: 10px;
        margin-bottom: 20px;
    ">
        📊 Original Word Count:
        <span style="color: #B9A7FF; font-weight: 700;">
            {original_word_count}
        </span>
        words
    </div>
    """,
    unsafe_allow_html=True
)


# --------------------------------
# 9. SUMMARY SETTINGS
# --------------------------------

st.markdown(
    '<div class="section-heading">⚙️ Summary Settings</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Customize the length and presentation of your summary.'
    '</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    summary_length = st.selectbox(
        "Summary Length",
        ["Short", "Medium", "Detailed"]
    )

with col2:

    summary_style = st.selectbox(
        "Summary Style",
        ["Paragraph", "Bullet Points"]
    )


# --------------------------------
# 10. SUMMARY GENERATION
# --------------------------------

st.write("")

summarize_button = st.button(
    "✨  Generate Summary",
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

                st.session_state.summary = generated_summary.strip()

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

st.markdown(
    '<div class="section-heading">📋 Generated Summary</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Your AI-generated summary and document statistics.'
    '</div>',
    unsafe_allow_html=True
)

summary_is_current = (
    st.session_state.summary
    and st.session_state.summary_input == input_text
    and st.session_state.summary_source == input_mode
    and st.session_state.summary_length == summary_length
    and st.session_state.summary_style == summary_style
)

if summary_is_current:

    raw_summary = st.session_state.summary

    if summary_style == "Bullet Points":
        display_summary = format_summary_as_bullets(raw_summary)
    else:
        display_summary = raw_summary

    summary_word_count = count_words(raw_summary)

    if original_word_count > 0:
        reduction = (
            (original_word_count - summary_word_count)
            / original_word_count
        ) * 100
    else:
        reduction = 0

    # --------------------------------
    # ANALYTICS CARDS
    # --------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="📄 Original Words",
            value=f"{original_word_count:,}"
        )

    with col2:
        st.metric(
            label="📝 Summary Words",
            value=f"{summary_word_count:,}"
        )

    with col3:
        st.metric(
            label="📉 Text Reduction",
            value=f"{reduction:.1f}%"
        )

    st.write("")

    # --------------------------------
    # SUMMARY CONTENT CARD
    # --------------------------------

    with st.container(border=True):

        st.markdown(
            """
            <div style="
                display:flex;
                align-items:center;
                justify-content:space-between;
                margin-bottom:18px;
            ">
                <span style="
                    color:#B9A7FF;
                    font-size:13px;
                    font-weight:700;
                    letter-spacing:1px;
                ">
                    AI GENERATED RESULT
                </span>
                <span style="
                    background:rgba(139,108,255,0.13);
                    color:#B9A7FF;
                    padding:5px 11px;
                    border-radius:20px;
                    font-size:11px;
                    font-weight:600;
                ">
                    READY
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(display_summary)

        st.divider()

        st.download_button(
            label="📥 Download Summary",
            data=display_summary,
            file_name="AI_Summary.txt",
            mime="text/plain",
            use_container_width=True
        )

else:

    # --------------------------------
    # EMPTY SUMMARY STATE
    # --------------------------------

    with st.container(border=True):

        # Use st.html() to render HTML directly.
        # This prevents the markup from appearing as a code block.

        st.html("""
        <div style="
            text-align:center;
            padding:35px 15px;
        ">

            <div style="
                font-size:42px;
                margin-bottom:12px;
            ">
                📄
            </div>

            <div style="
                font-size:18px;
                font-weight:650;
                color:#E8EAF0;
                margin-bottom:8px;
            ">
                Your summary will appear here
            </div>

            <div style="
                font-size:13px;
                color:#9294A5;
            ">
                Add your content, choose your settings
                and generate your first summary.
            </div>

        </div>
        """)


# --------------------------------
# 12. FOOTER
# --------------------------------

st.divider()

st.markdown("""
<div class="footer">
    <span>AI Text Summarizer</span>
    &nbsp;|&nbsp;
    Built with Python, Streamlit and Transformers
</div>
""", unsafe_allow_html=True)
