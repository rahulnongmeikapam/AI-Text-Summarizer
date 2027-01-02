# AI Text Summarizer



An AI-powered text summarization application built with Python and Streamlit. It converts lengthy documents into concise, meaningful summaries using a hybrid summarization approach.

## 🚀 Live Demo

[**AI Text Summarizer — Open Live App**](https://ai-text-summarizer-project.streamlit.app/))



Users can paste text or upload PDF documents, choose their preferred summary length, and download the generated results.



## Features



- **Multiple Input Methods:** Paste text directly or upload a PDF document.

- **AI-Powered Summarization:** Uses the DistilBART model (`sshleifer/distilbart-cnn-12-6`).

- **Hybrid Summarization:** Combines AI-generated chunk summaries with source-sentence selection.

- **Long Document Support:** Splits lengthy documents into manageable chunks.

- **Three Summary Lengths:** Choose Short, Medium, or Detailed.

- **Two Output Formats:** Display summaries as paragraphs or bullet points.

- **PDF Text Extraction:** Extracts text page by page using PyPDF.

- **Summary Statistics:** Displays original word count, summary word count, and text reduction percentage.

- **Download Option:** Download the generated summary as a `.txt` file.

- **Error Handling:** Handles empty input, short text, encrypted PDFs, and documents without extractable text.



## Technologies Used



| Technology | Purpose |

|---|---|

| Python | Core programming language |

| Streamlit | Web application interface |

| PyTorch | Deep learning framework |

| Hugging Face Transformers | Pre-trained summarization model |

| DistilBART | AI summarization model |

| PyPDF | PDF text extraction |

| Regular Expressions | Text cleaning and processing |



## Project Structure



```text

AI-Text-Summarizer/

│

├── app.py                  # Main Streamlit application

├── summarizer.py           # Hybrid summarization logic

├── pdf_utils.py            # PDF text extraction

├── requirements.txt        # Project dependencies

├── README.md               # Project documentation

│

├── test_model.py           # Model testing

├── test_pdf.py             # PDF extraction testing

├── test_long_document.py   # Long document testing

└── test_no_headings.py     # Document without headings testing

```
## Application Screenshots

### Main Interface
![Main application interface](screenshots/app_home.png)

### Generated Summary
![Generated summary with analytics](screenshots/generated_summary.png)

### PDF Upload and Text Extraction
![PDF upload interface](screenshots/pdf_upload.png)


## How It Works



The application follows a hybrid summarization workflow:



1\. **Input Processing:** Accepts text pasted by the user or extracts text from an uploaded PDF.

2\. **Text Cleaning:** Removes unnecessary whitespace and prepares the document for processing.

3\. **Document Chunking:** Divides lengthy documents into smaller sections or chunks while preserving relevant context.

4\. **AI Summarization:** Uses DistilBART to generate intermediate summaries for each chunk.

5\. **Sentence Ranking:** Evaluates original document sentences using AI relevance, sentence position, and topic diversity.

6\. **Summary Generation:** Selects relevant sentences from the original document and reconstructs the final summary in the original content order.

7\. **Output Formatting:** Displays the result as a paragraph or bullet points, with summary statistics and a download option.



### Hybrid Summarization Strategy



Unlike a purely abstractive approach, which generates new sentences, this project uses AI-generated intermediate summaries to help identify important sentences from the original document.



The sentence-ranking mechanism considers:



- AI relevance: 50%

- Position score: 25%

- Topic diversity: 25%



This approach aims to preserve important information from the source document while reducing unsupported generated wording.



## Installation and Setup



### 1. Clone the Repository



```bash

git clone https://github.com/rahulnongmeikapam/AI-Text-Summarizer.git

cd AI-Text-Summarizer

```



Replace `your-username` with your GitHub username.



### 2. Create a Virtual Environment



```bash

python -m venv venv

```



### 3. Activate the Virtual Environment



For Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



### 4. Install Dependencies



```bash

pip install -r requirements.txt

```



### 5. Run the Application



```bash

streamlit run app.py

```



The application will open in your default browser. If it does not, open the local URL displayed in the terminal.



**Note:** The first execution may take longer because the pre-trained DistilBART model needs to be downloaded from Hugging Face.



## Requirements



- Python 3.13.0 (development environment)

- Internet connection for the initial model download

- Sufficient memory and storage for the model and dependencies



## Limitations



- Scanned PDFs and image-only documents are not supported because OCR has not been implemented.

- PDF extraction works with text-based PDF documents.

- Summarization quality depends on the input document and the relevance of its sentences.

- The model runs on CPU in the current implementation, so processing lengthy documents may take time.

- The final summary uses selected source sentences, so some paraphrasing and flexibility of fully generative summarization are sacrificed.



## Future Improvements



- Add OCR support for scanned PDF documents.

- Improve sentence selection and summary coverage.

- Add support for DOCX and other document formats.

- Introduce additional summarization models.

- Add multilingual summarization.

- Improve processing speed and user experience.



## Author

Nongmeikapam Rahul Singh

Developed as an AI-based text summarization project using Python, Streamlit, and Hugging Face Transformers.



---



**AI Text Summarizer – Turning lengthy documents into concise information.**

