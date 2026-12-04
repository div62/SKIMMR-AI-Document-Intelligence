# SKIMMR — AI-Powered Document Intelligence

**Ask questions. Explore ideas. Get answers grounded in your PDFs.**

SKIMMR is a desktop-based document intelligence application that uses **Retrieval-Augmented Generation (RAG)** to help users interact with PDF documents through natural-language questions.

Instead of manually searching through pages, users can upload documents, ask questions, explore important information, and receive AI-generated responses supported by relevant document excerpts and source references.

SKIMMR combines Python, LangChain, Gemini AI, Hugging Face embeddings, ChromaDB, and CustomTkinter to create an interactive document-question-answering experience.

---

## 1. Project Overview

Reading and extracting information from lengthy PDF documents can be time-consuming. Finding specific information often requires manually searching multiple pages and repeatedly reviewing sections.

SKIMMR aims to simplify this process by allowing users to communicate with their documents through natural language.

The application follows a Retrieval-Augmented Generation (RAG) approach:

1. Users upload one or more PDF documents.
2. The application extracts text from the documents.
3. Extracted text is divided into smaller chunks.
4. An embedding model converts these chunks into numerical vectors.
5. ChromaDB stores the document embeddings.
6. When a user asks a question, relevant document chunks are retrieved.
7. Retrieved content is provided to the Gemini language model.
8. The model generates an answer based on the retrieved context.
9. The application displays the answer along with available source references.

## 2. Problem Statement

Traditional PDF reading and searching methods can become inefficient when working with lengthy documents.

Common challenges include:

- Finding specific information across multiple pages.
- Understanding lengthy technical documents.
- Extracting important points manually.
- Identifying key topics and concepts.
- Repeatedly searching through documents for answers.

SKIMMR addresses these challenges through an AI-powered document interaction system that makes information retrieval more convenient and interactive.

## 3. Key Features

### PDF Document Management
- Upload PDF documents.
- Work with multiple documents in the same session.
- View document details such as filename, size, page count, and processing status.
- Remove documents when they are no longer required.
- Rebuild the document index when necessary.
- Display helpful feedback when a PDF cannot be processed.

### AI-Powered Document Question Answering
- Ask questions using natural language.
- Retrieve relevant information using semantic similarity.
- Generate answers using the Gemini language model.
- Display source information associated with retrieved content.
- Support contextual follow-up questions using recent chat history.

### Document Insights

SKIMMR provides shortcuts for common document-exploration tasks:

- Summarise relevant document content.
- Extract key points.
- Identify important topics.
- Generate frequently asked questions.
- Extract action items.
- Generate keywords.

**Note:** The coverage of these insight features depends on the document context retrieved for a request. A retrieved-context summary should not be considered an exhaustive summary of every page in a long PDF.

### Interactive Desktop Interface
- Dark-themed graphical interface.
- Built using CustomTkinter.
- Dedicated Home, Documents, Chat, Insights, and Settings sections.
- Interactive chat interface.
- Loading and processing indicators.
- Source cards for inspecting retrieved information.
- Chat history controls.
- Adjustable text-size settings.

### Intelligent Document Processing
- PDF text extraction.
- Text chunking.
- Semantic embeddings.
- Vector-based document retrieval.
- ChromaDB integration.
- Cached embedding-model initialization.
- Separate vector collections for index builds to help avoid retrieving stale document data.

---

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CustomTkinter | Desktop graphical user interface |
| LangChain | RAG and document-processing framework |
| Google Gemini API | AI-powered answer generation |
| Hugging Face | Embedding model integration |
| Sentence Transformers | Text embedding generation |
| all-MiniLM-L6-v2 | Semantic embedding model |
| ChromaDB | Vector database |
| PyPDF / pypdf | PDF text extraction |
| python-dotenv | Environment variable management |
| pytest | Testing framework |

---

## 5. System Architecture

SKIMMR uses Retrieval-Augmented Generation (RAG), which combines information retrieval with large language models.

### RAG Workflow

```text
                 USER
                   |
                   v
             Upload PDFs
                   |
                   v
           PDF Text Extraction
                   |
                   v
              Text Chunking
                   |
                   v
          Embedding Generation
                   |
                   v
              ChromaDB
                   |
                   |
             User Question
                   |
                   v
         Question Interpretation
                   |
                   v
          Semantic Retrieval
                   |
                   v
       Relevant Document Chunks
                   |
                   v
             Gemini LLM
                   |
                   v
          Answer Generation
                   |
                   v
       Answer + Source References
                   |
                   v
              SKIMMR GUI
```

### Main Components

**1. PDF Loader**

Extracts text from uploaded PDF documents and maintains page-related metadata.

**2. Text Splitter**

Divides extracted document text into smaller chunks to improve retrieval.

**3. Embedding Model**

Converts text into numerical vector representations using the `all-MiniLM-L6-v2` model.

**4. Vector Database**

ChromaDB stores document embeddings and enables semantic similarity searches.

**5. Retriever**

Finds document chunks that are relevant to the user's question.

**6. Language Model**

Google Gemini generates answers using the retrieved document context.

**7. Graphical Interface**

CustomTkinter provides the desktop interface through which users upload documents, interact with the chatbot, and explore document insights.

---

## 6. Project Structure

```text
SKIMMR/
│
├── gui/
│   └── app.py
│
├── src/
│   ├── pdf_loader.py
│   ├── text_splitter.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── rag_pipeline.py
│   └── llm.py
│
├── tests/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

### Directory Explanation

| File / Directory | Description |
|---|---|
| `gui/` | Contains the desktop application interface. |
| `app.py` | Implements the CustomTkinter application. |
| `src/` | Contains the core application logic. |
| `pdf_loader.py` | Handles PDF text extraction. |
| `text_splitter.py` | Divides documents into chunks. |
| `embeddings.py` | Initializes the embedding model. |
| `vector_store.py` | Handles ChromaDB operations. |
| `rag_pipeline.py` | Implements document retrieval and answer generation. |
| `llm.py` | Handles Gemini model interaction and prompts. |
| `main.py` | Application entry point. |
| `requirements.txt` | Lists project dependencies. |
| `.env` | Stores local API configuration. |
| `.gitignore` | Specifies files excluded from Git. |

---

## 7. Installation and Setup

### Prerequisites

Before running SKIMMR, ensure that you have:

- Python 3.10 or a compatible version supported by the dependencies.
- Git installed.
- A Google Gemini API key.
- An active internet connection for API access and initial model downloads.

### Step 1: Clone the Repository

```bash
git clone https://github.com/div62/SKIMMR-AI-Document-Intelligence.git
```

Navigate to the project directory:

```bash
cd SKIMMR-AI-Document-Intelligence
```

### Step 2: Create a Virtual Environment

For Windows:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

For macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the API Key

Create a `.env` file in the project root directory.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Security Warning:** Never upload your actual API key to GitHub. Ensure that `.env` is included in `.gitignore`.

---

## 8. Running the Application

After completing the installation and configuration, execute:

```bash
python main.py
```

Alternatively, the GUI module can be launched using:

```bash
python -m gui.app
```

The application will initialize its required components and open the SKIMMR desktop interface.

**Note:** The first execution may take additional time because the embedding model needs to be downloaded and initialized.

---

## 9. How to Use SKIMMR

1. Launch the SKIMMR application.
2. Navigate to the Documents section.
3. Upload one or more PDF documents.
4. Wait for document inspection and processing to complete.
5. Open the Chat section.
6. Enter a question related to the uploaded documents.
7. Review the AI-generated response.
8. Inspect the source references to verify the retrieved information.
9. Explore the Insights section to access available document-analysis shortcuts.
10. Manage your uploaded documents whenever required.

For better results, ask clear and specific questions related to the document content.

---

## 10. Example Questions

Depending on the contents of the uploaded PDF, users can ask questions such as:

- What is the main topic of this document?
- Explain the concept discussed in this section.
- What are the important points about machine learning?
- List the advantages mentioned in the document.
- What steps are recommended in the document?
- Generate frequently asked questions from this material.
- Identify the important topics covered in this PDF.

These are example questions; the application can only provide document-grounded answers when relevant information is available.

---

## 11. Limitations

SKIMMR is an evolving project, and the following limitations should be considered:

**PDF Extraction:** The current workflow extracts embedded text. Scanned or image-only PDFs may require OCR support.

**Retrieval Coverage:** Answers depend on the document chunks retrieved for a question. Some relevant information in a lengthy document may not be included in the retrieved context.

**Whole-Document Summarisation:** Summaries generated from retrieved chunks may not cover every page. Exhaustive summarisation requires a dedicated pipeline that processes all document chunks.

**AI-Generated Responses:** Language models can occasionally generate incomplete or inaccurate information. Important answers should always be verified against the original PDF.

**Internet Dependency:** Gemini API functionality requires internet connectivity and a valid API key.

**Session-Based Vector Storage:** The current vector-store implementation does not configure persistent storage. The document index may need to be rebuilt after restarting the application.

---

## 12. Future Improvements

Potential enhancements for future versions include:

- OCR support for scanned PDF documents.
- Persistent document storage and indexing.
- Advanced whole-document summarisation.
- Improved retrieval accuracy and relevance ranking.
- Better handling of tables and complex PDF layouts.
- Document comparison across multiple PDFs.
- Exporting summaries and answers.
- More comprehensive automated testing.
- Support for additional document formats.

---

## 13. Security and Privacy

- Store API keys in local environment variables.
- Never commit `.env` files or private credentials.
- Keep virtual environments and unnecessary generated files out of the repository.
- Avoid uploading confidential documents unless authorised.
- Review the data-handling policies of external AI services before processing sensitive documents.

---

## 14. Contributing

Contributions and suggestions are welcome.

To contribute:

1. Fork the repository.
2. Create a new feature branch.
3. Implement and test your changes.
4. Commit your changes with a descriptive message.
5. Submit a pull request explaining your contribution.

---

## 15. License

A license has not yet been specified for this project.

If you intend to distribute SKIMMR as an open-source project, add an appropriate `LICENSE` file and make sure you understand its terms.

---

## Project Information

**Project Name:** SKIMMR  
**Project Type:** AI-Powered Document Intelligence System  
**Domain:** Generative AI | Natural Language Processing | Retrieval-Augmented Generation  
**Programming Language:** Python  
**Repository:** `div62/SKIMMR-AI-Document-Intelligence`

SKIMMR is a practical implementation of document processing, semantic search, vector databases, and LLM-powered question answering through a desktop application.
