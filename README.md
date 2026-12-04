SKIMMR - AI-Powered Document Intelligence
Ask questions. Explore ideas. Get answers grounded in your PDFs.

SKIMMR is a desktop-based document intelligence application that uses
Retrieval-Augmented Generation (RAG) to help users interact with PDF
documents through natural-language questions. Instead of manually
searching through pages, users can add documents, ask questions, and
receive AI-generated responses supported by relevant document excerpts
and source references.

The application combines a Python desktop interface with document
processing, semantic search, vector storage, and a large language model.
Table of Contents
- Overview
- The Problem
- Key Features
- How SKIMMR Works
- Technology Stack
- Project Structure
- Requirements
- Installation
- Configuration
- Run the Application
- Using SKIMMR
- Example Questions
- Limitations
- Future Improvements
- Security and Privacy
- Contributing
- License
Overview
Reading and extracting information from lengthy documents can be
time-consuming. SKIMMR aims to make this process more interactive by
allowing users to ask questions in natural language and retrieve
information relevant to the contents of their PDFs.

The application follows a RAG workflow:
1. A user adds one or more supported PDF documents.
2. SKIMMR extracts their text and divides it into smaller chunks.
3. An embedding model converts the chunks into numerical
   representations.
4. ChromaDB stores the vectors for semantic retrieval.
5. When a user asks a question, SKIMMR retrieves relevant chunks.
6. The retrieved context is sent to the configured Gemini model.
7. The model generates an answer grounded in the retrieved document
   content.
8. SKIMMR displays the response and its available source references.
Important: SKIMMR is designed to answer from the document content
made available to its retrieval pipeline. It is not a general-purpose
search engine and should not be treated as a substitute for checking the
original source.
The Problem
Working with PDFs often involves:
- Searching through many pages to find a particular detail.
- Re-reading sections to understand a topic.
- Manually collecting key information.
- Switching between documents to compare relevant material.
SKIMMR provides a conversational interface over PDF content to make
document exploration faster and more convenient.
Key Features
PDF document management
- Add PDF documents to the application.
- Work with multiple documents in the same session.
- View document information such as file name, size, page count, and
  processing status.
- Remove documents and rebuild the retrieval index when needed.
- Receive user-facing feedback when a PDF cannot be processed.
AI-powered document Q&A
- Ask questions in natural language.
- Retrieve semantically relevant document passages.
- Generate responses using the configured Gemini model.
- Display source information associated with retrieved passages.
- Use recent conversation context to help interpret follow-up
  questions.
Document insights
The interface provides shortcuts for common document-exploration tasks,
including: - Summarising relevant document content. - Extracting key
points. - Identifying important topics. - Generating frequently asked
questions. - Extracting action items. - Generating keywords.

The quality and coverage of these insight actions depend on the context
retrieved for the request. They should not be interpreted as guaranteed
exhaustive analysis of every page in a PDF.
Desktop interface
- Dark-themed CustomTkinter interface.
- Dedicated navigation areas for Home, Documents, Chat, Insights, and
  Settings.
- Chat interface with loading and response states.
- Source cards for inspecting retrieved material.
- Chat history controls.
- Adjustable text-size settings.
Processing and retrieval
- Text extraction from PDF files.
- Text chunking for retrieval.
- Sentence-transformer embeddings.
- ChromaDB vector storage.
- Cached embedding-model initialization during the application
  session.
- Separate vector collections for index builds to help prevent results
  from older document sets from leaking into a newly built index.
How SKIMMR Works
SKIMMR uses Retrieval-Augmented Generation (RAG). RAG combines
information retrieval with language generation. Rather than asking a
language model to answer using only its general training, the
application first searches the supplied documents for relevant content
and then provides that content as context for answer generation.
                  USER
                   |
                   v
          Add PDF document(s)
                   |
                   v
            PDF text extraction
                   |
                   v
             Text chunking
                   |
                   v
          Embedding generation
                   |
                   v
             ChromaDB store
                   |
                   |  User asks a question
                   v
          Question interpretation
                   |
                   v
          Semantic retrieval
                   |
                   v
       Relevant document passages
                   |
                   v
             Gemini LLM
                   |
                   v
       Answer + source references
                   |
                   v
             SKIMMR GUI
Main RAG components
  Component                           Responsibility
  PDF loader                          Extracts text and page metadata
from PDF files.

  Text splitter                       Divides extracted text into smaller
chunks for retrieval.

  Embedding model                     Converts text chunks and questions
into vector representations.

  ChromaDB                            Stores and searches document
vectors.

  Retriever                           Finds document chunks relevant to a
user's question.

  Gemini model                        Generates a response using the
retrieved context.
CustomTkinter GUI                   Provides the desktop experience for
document interaction.
Technology Stack
  Technology                           Purpose
  Python                               Core application language
CustomTkinter                        Desktop graphical user interface
LangChain                            Document-processing and RAG components
Google Gemini API                    Language-model responses and question processing
Hugging Face Sentence Transformers   Text embeddings
all-MiniLM-L6-v2                   Embedding model used by the application
ChromaDB                             Vector database for semantic retrieval
PyPDF / pypdf                        PDF text extraction and document inspection
python-dotenv                        Loading configuration from environment variables
pytest                               Test framework
Project Structure
The following is a high-level view of the application. Individual files
may vary as the project evolves.
SKIMMR/
│
├── gui/
│   └── app.py                 # Desktop application interface
│
├── src/
│   ├── pdf_loader.py          # PDF text extraction
│   ├── text_splitter.py       # Document chunking
│   ├── embeddings.py          # Embedding model initialization
│   ├── vector_store.py        # ChromaDB vector-store operations
│   ├── rag_pipeline.py        # Retrieval and answer-generation workflow
│   └── llm.py                 # Gemini model and prompt functions
│
├── tests/                     # Automated tests, if included
│
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── .env                       # Local API configuration (not committed)
├── .gitignore                 # Files excluded from Git
└── README.md                  # Project documentation
Requirements
Before installing SKIMMR, make sure you have:
- Python 3.10 or a compatible version supported by the installed
  dependencies.
- Git.
- A Google Gemini API key.
- An internet connection for API access and the initial download of
  the embedding model.
- A Windows, macOS, or Linux environment capable of running the
  required Python packages and Tkinter.
Dependency compatibility can vary by Python version. If installation
fails on a newer Python release, use a Python version supported by the
relevant packages.
Installation
1. Clone the repository
git clone https://github.com/div62/SKIMMR-AI-Document-Intelligence.git
cd SKIMMR-AI-Document-Intelligence
2. Create a virtual environment
Windows PowerShell:
python -m venv .venv
.venv\Scripts\Activate.ps1
macOS / Linux:
python3 -m venv .venv
source .venv/bin/activate
3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
Configuration
SKIMMR requires a Gemini API key for language-model functionality.
1. Create a file named .env in the project root.
2. Add the following line:
GEMINI_API_KEY=your_gemini_api_key_here
3. Replace the placeholder with your own API key.
Keep the .env file private. It should be excluded from Git using
.gitignore. Never commit API keys or paste them into public issues,
screenshots, or source code.
Run the Application
From the project root, with the virtual environment activated, run:
python main.py
If you are running the GUI module directly, the following command may
also be used:
python -m gui.app
The first run may take longer because the embedding model needs to be
downloaded and initialized.
Using SKIMMR
A typical workflow looks like this:
1. Launch the application.
2. Open the Documents area.
3. Add one or more text-based PDF files.
4. Wait for document inspection and indexing to complete.
5. Open Chat and enter a question about the uploaded material.
6. Review the generated answer.
7. Inspect the displayed source references to verify the supporting
   passages.
8. Use the Insights area for supported document-exploration tasks.
9. Add or remove documents as needed and rebuild the index when
   prompted.
For best results, begin with a clear question that uses terminology
found in the document. Always verify important information against the
original PDF.
Example Questions
The following are examples of questions a user could ask, depending on
the content of the uploaded PDF:
- "What is the main topic of this document?"
- "Explain the concept introduced in the second section."
- "What are the key points about machine learning?"
- "List the advantages mentioned in the document."
- "What steps does the document recommend?"
- "Generate frequently asked questions from the relevant material."
These are example prompts, not claims that every PDF will contain
answers to them.
Limitations
SKIMMR is an evolving project. The following considerations are
important when using it:
- PDF text extraction: The current PDF workflow is based on
  extracting embedded text. Scanned PDFs and image-only pages may not
  provide extractable text and may require OCR support.
- Retrieval coverage: RAG answers are based on the chunks
  retrieved for a question. A response may not represent every
  relevant passage in a long document.
- Whole-document summaries: A summary generated from retrieved
  context may cover only selected parts of a PDF. Exhaustive,
  whole-document summarisation requires a dedicated workflow that
  processes all document chunks, potentially in batches.
- Model output: AI-generated responses can be incomplete or
  incorrect. Check important claims against the cited source passages
  and original document.
- API and network dependency: Gemini responses require a working
  API key, network access, and service availability.
- Session storage: The current vector-store setup creates a
  separate collection for each index build and does not configure a
  persistent Chroma storage directory. Unless persistence is added,
  the index may need to be rebuilt after restarting the application.
- Language and document quality: Extraction and retrieval quality
  can vary with document formatting, language, tables, columns, and
  unusual layouts.
Future Improvements
Potential future development areas include:
- OCR support for scanned and image-only PDFs.
- Persistent document indexing across application restarts.
- More advanced whole-document summarisation.
- Improved retrieval evaluation and relevance ranking.
- Better handling of tables, multi-column layouts, and mixed-language
  documents.
- Exporting answers, summaries, and extracted insights.
- Automated test coverage for PDF processing, retrieval, and GUI
  workflows.
- Improved document comparison across multiple PDFs.
These are possible enhancements, not features that should be assumed to
be present in the current release.
Security and Privacy
- Keep API keys in a local .env file.
- Ensure .env, virtual environments, private documents, generated
  databases, and other local-only files are excluded from Git where
  appropriate.
- Do not upload confidential or sensitive PDFs unless you are
  authorised to do so.
- Review the privacy and data-handling terms of any external AI
  service used with the application.
- Check the repository contents before every public push.
Contributing
Contributions, bug reports, and improvement suggestions are welcome.

For a contribution:
1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Commit your work with a descriptive message.
5. Open a pull request explaining the change.
License
A license has not been specified in this repository documentation. Add a
LICENSE file before presenting the project as open source, and choose
a license whose terms you understand.
Project Information
Project: SKIMMR - AI-Powered Document Intelligence
Category: Python Desktop Application | Generative AI |
Retrieval-Augmented Generation
Repository: div62/SKIMMR-AI-Document-Intelligence

Built as a practical project to explore document processing, semantic
retrieval, vector databases, and LLM-powered applications.
