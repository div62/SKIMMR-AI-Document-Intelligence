import os
import queue
import re
import threading
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from src.rag_pipeline import build_rag_pipeline, ask_question
from src.vector_store import delete_vector_store
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
DESK = "#0E1626"
SIDEBAR = "#131D31"
RAISED = "#1A2640"
RULE = "#263456"
PAGE = "#E6E9EF"
PAGE_INK = "#1A2233"
SOURCE = "#CFD6E2"
HIGHLIGHT = "#FFE46B"
HIGHLIGHT_HOVER = "#FFEE99"
TEXT = "#E8ECF4"
MUTED = "#8593AD"
FAINT = "#5A6883"
GOOD = "#7BE0A6"
BUSY = "#8FB8FF"
BAD = "#FF7F7F"
SERIF = "Georgia"
SANS = "Arial"
FONT_SIZES = {"Small": 12, "Medium": 14, "Large": 17}
NAV = [("home", "Home"), ("documents", "Documents"), ("chat", "Chat"), ("insights", "Insights"), ("settings", "Settings")]
STARTERS = ["Summarize this document", "What are the key findings?", "List the action items"]
INSIGHTS = [
    ("Summarize entire PDF", "Summarize the entire document in a clear, structured way."),
    ("Extract key points", "Extract the key points from the document as a list."),
    ("Identify important topics", "Identify the most important topics covered in the document."),
    ("Generate FAQs", "Generate frequently asked questions and answers based on the document."),
    ("Extract action items", "Extract all action items, tasks, and next steps mentioned in the document."),
    ("Generate keywords", "List the important keywords in the document."),
]

BROAD_PROMPTS = set(STARTERS) | {prompt for _, prompt in INSIGHTS}


def plural(count, word):
    return f"{count} {word}" + ("" if count == 1 else "s")


def format_size(size):
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    return f"{size / 1024:.0f} KB"


def inspect_pdf(path):
    if PdfReader is None:
        return None, None
    try:
        reader = PdfReader(path)
        if reader.is_encrypted and not reader.decrypt(""):
            return None, "This PDF is password-protected. Remove the password, then retry."
        pages = len(reader.pages)
    except Exception:
        return None, "This file could not be opened as a PDF."
    for page in reader.pages:
        try:
            if (page.extract_text() or "").strip():
                return pages, None
        except Exception:
            continue
    return pages, "No readable text found. This looks like a scanned or image-only PDF."


def friendly_error(message):
    text = str(message)
    if "non-empty" in text or "Expected Embeddings" in text:
        return "No text could be split into chunks. The PDF may be scanned or empty."
    return text


def normalize_answer(payload):
    if isinstance(payload, dict):
        answer = str(payload.get("answer", ""))
        raw_sources = payload.get("sources", []) or []
    else:
        answer = str(payload)
        raw_sources = []
    sources = []
    for source in raw_sources:
        if isinstance(source, dict):
            name = source.get("source") or source.get("file") or source.get("name") or "Unknown"
            sources.append({
                "name": os.path.basename(str(name)),
                "page": source.get("page", "?"),
                "text": str(source.get("text") or source.get("content") or ""),
            })
    return answer, sources


def clean_markdown(text):
    text = re.sub(r"(?m)^[ \t]*#{1,6}[ \t]*", "", text)
    text = re.sub(r"(?m)^[ \t]*[*-][ \t]+", "\u2022 ", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(?=\S)([^*\n]+?)(?<=\S)\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    return text.strip()


class SkimmrApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SKIMMR")
        self.geometry("1240x780")
        self.minsize(1040, 680)
        self.configure(fg_color=DESK)
        self.documents = []
        self.recent_paths = []
        self.vector_store = None
        self.messages = []
        self.archives = []
        self.viewing = None
        self.pending = False
        self.loading_label = None
        self.loading_step = 0
        self.anim_token = 0
        self.font_size = FONT_SIZES["Medium"]
        self.current_page = None
        self.broad_next = False
        self.build_shell()
        self.show_page("home")
        self.refresh_all()

    def build_shell(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=SIDEBAR)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        ctk.CTkLabel(self.sidebar, text="SKIMMR", font=(SERIF, 32, "bold"), text_color=TEXT, anchor="w").pack(anchor="w", padx=24, pady=(32, 0))
        ctk.CTkLabel(self.sidebar, text="Read Less. Understand More.", font=(SANS, 12), text_color=MUTED, anchor="w").pack(anchor="w", padx=24, pady=(2, 30))
        self.nav_buttons = {}
        for key, label in NAV:
            button = ctk.CTkButton(self.sidebar, text=label, anchor="w", height=42, corner_radius=10, fg_color="transparent", hover_color=RAISED, text_color=MUTED, font=(SANS, 14), command=lambda k=key: self.show_page(k))
            button.pack(fill="x", padx=16, pady=3)
            self.nav_buttons[key] = button
        self.sidebar_status = ctk.CTkLabel(self.sidebar, text="", font=(SANS, 12), text_color=MUTED, anchor="w", justify="left", wraplength=190)
        self.sidebar_status.pack(side="bottom", anchor="w", padx=24, pady=24)
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(side="left", fill="both", expand=True, padx=36, pady=30)
        self.views = {
            "home": self.build_home(),
            "documents": self.build_documents(),
            "chat": self.build_chat(),
            "insights": self.build_insights(),
            "settings": self.build_settings(),
        }

    def show_page(self, key):
        for view in self.views.values():
            view.pack_forget()
        self.views[key].pack(fill="both", expand=True)
        self.current_page = key
        for name, button in self.nav_buttons.items():
            active = name == key
            button.configure(fg_color=RAISED if active else "transparent", text_color=HIGHLIGHT if active else MUTED)
        if key == "chat":
            self.render_chat()
            self.question_entry.focus_set()

    def build_home(self):
        view = ctk.CTkFrame(self.container, fg_color="transparent")
        left = ctk.CTkFrame(view, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(left, text="SKIMMR", font=(SERIF, 64, "bold"), text_color=TEXT, anchor="w").pack(anchor="w")
        ctk.CTkLabel(left, text="Read Less. Understand More.", font=(SERIF, 22, "italic"), text_color=HIGHLIGHT, anchor="w").pack(anchor="w", pady=(0, 28))
        ctk.CTkButton(left, text="Upload PDFs", width=200, height=46, corner_radius=10, fg_color=HIGHLIGHT, hover_color=HIGHLIGHT_HOVER, text_color=DESK, font=(SANS, 15, "bold"), command=self.upload_pdfs).pack(anchor="w")
        ctk.CTkLabel(left, text="Recent documents", font=(SANS, 13, "bold"), text_color=TEXT, anchor="w").pack(anchor="w", pady=(34, 8))
        self.recent_frame = ctk.CTkFrame(left, fg_color="transparent")
        self.recent_frame.pack(anchor="w", fill="x")
        ctk.CTkLabel(left, text="Suggested prompts", font=(SANS, 13, "bold"), text_color=TEXT, anchor="w").pack(anchor="w", pady=(26, 8))
        for prompt in STARTERS:
            ctk.CTkButton(left, text=prompt, width=260, height=36, corner_radius=18, fg_color=RAISED, hover_color=RULE, text_color=TEXT, font=(SANS, 13), command=lambda p=prompt: self.ask(p)).pack(anchor="w", pady=3)
        self.hero = tk.Canvas(view, width=340, height=300, bg=DESK, highlightthickness=0)
        self.hero.pack(side="right", anchor="n", padx=(20, 0), pady=40)
        self.draw_hero()
        return view

    def draw_hero(self):
        c = self.hero
        c.delete("all")
        c.create_rectangle(70, 30, 300, 250, fill=RAISED, outline="")
        c.create_rectangle(50, 50, 280, 270, fill=RULE, outline="")
        c.create_rectangle(36, 60, 262, 280, fill=PAGE, outline="")
        for i in range(8):
            y = 92 + i * 22
            c.create_line(60, y, 236, y, fill="#A9B3C4", width=3)
        c.create_rectangle(54, 150, 244, 176, fill=HIGHLIGHT, outline="")

    def refresh_home(self):
        for widget in self.recent_frame.winfo_children():
            widget.destroy()
        if not self.recent_paths:
            ctk.CTkLabel(self.recent_frame, text="Documents you open will show up here.", font=(SANS, 13), text_color=FAINT, anchor="w").pack(anchor="w")
            return
        for path in self.recent_paths[:3]:
            ctk.CTkButton(self.recent_frame, text=os.path.basename(path), width=260, anchor="w", height=34, corner_radius=8, fg_color="transparent", hover_color=RAISED, text_color=TEXT, font=(SANS, 13), command=lambda p=path: self.open_recent(p)).pack(anchor="w", pady=2)

    def build_documents(self):
        view = ctk.CTkFrame(self.container, fg_color="transparent")
        head = ctk.CTkFrame(view, fg_color="transparent")
        head.pack(fill="x")
        ctk.CTkLabel(head, text="Documents", font=(SERIF, 30), text_color=TEXT, anchor="w").pack(side="left")
        ctk.CTkButton(head, text="Upload PDFs", width=160, height=40, corner_radius=10, fg_color=HIGHLIGHT, hover_color=HIGHLIGHT_HOVER, text_color=DESK, font=(SANS, 14, "bold"), command=self.upload_pdfs).pack(side="right")
        self.documents_list = ctk.CTkScrollableFrame(view, fg_color=SIDEBAR, corner_radius=16)
        self.documents_list.pack(fill="both", expand=True, pady=(22, 0))
        return view

    def refresh_documents(self):
        for widget in self.documents_list.winfo_children():
            widget.destroy()
        if not self.documents:
            ctk.CTkLabel(self.documents_list, text="No documents yet. Upload PDFs to start.", font=(SANS, 14), text_color=FAINT).pack(pady=40)
            return
        colors = {"Processing": BUSY, "Ready": GOOD, "Failed": BAD}
        for document in self.documents:
            card = ctk.CTkFrame(self.documents_list, fg_color=RAISED, corner_radius=12)
            card.pack(fill="x", padx=12, pady=6)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=18, pady=14)
            ctk.CTkLabel(info, text=document["name"], font=(SANS, 15, "bold"), text_color=TEXT, anchor="w").pack(anchor="w")
            pages = document["pages"]
            pages_text = plural(pages, "page") if isinstance(pages, int) else "page count unknown"
            details = f"{format_size(document['size'])}, {pages_text}, uploaded {document['uploaded']}"
            ctk.CTkLabel(info, text=details, font=(SANS, 12), text_color=MUTED, anchor="w").pack(anchor="w", pady=(3, 0))
            if document["error"]:
                ctk.CTkLabel(info, text=document["error"], font=(SANS, 12), text_color=BAD, anchor="w", justify="left", wraplength=460).pack(anchor="w", pady=(6, 0))
            ctk.CTkLabel(card, text=document["status"], font=(SANS, 13, "bold"), text_color=colors[document["status"]]).pack(side="left", padx=12)
            actions = ctk.CTkFrame(card, fg_color="transparent")
            actions.pack(side="right", padx=18)
            if document["status"] == "Failed":
                ctk.CTkButton(actions, text="Retry", width=90, height=32, corner_radius=8, fg_color=HIGHLIGHT, hover_color=HIGHLIGHT_HOVER, text_color=DESK, font=(SANS, 12, "bold"), command=lambda p=document["path"]: self.retry_document(p)).pack(pady=(0, 6))
            ctk.CTkButton(actions, text="Remove", width=90, height=32, corner_radius=8, fg_color="transparent", border_width=1, border_color=RULE, hover_color=RULE, text_color=MUTED, font=(SANS, 12), command=lambda p=document["path"]: self.remove_document(p)).pack()

    def build_chat(self):
        view = ctk.CTkFrame(self.container, fg_color="transparent")
        head = ctk.CTkFrame(view, fg_color="transparent")
        head.pack(fill="x")
        titles = ctk.CTkFrame(head, fg_color="transparent")
        titles.pack(side="left")
        ctk.CTkLabel(titles, text="Ask your documents", font=(SERIF, 30), text_color=TEXT, anchor="w").pack(anchor="w")
        self.chat_status = ctk.CTkLabel(titles, text="", font=(SANS, 13), text_color=MUTED, anchor="w")
        self.chat_status.pack(anchor="w", pady=(4, 0))
        controls = ctk.CTkFrame(head, fg_color="transparent")
        controls.pack(side="right")
        self.history_menu = ctk.CTkOptionMenu(controls, values=["Current chat"], command=self.on_history_select, width=200, height=36, corner_radius=10, fg_color=RAISED, button_color=RULE, button_hover_color=RULE, dropdown_fg_color=RAISED, dropdown_hover_color=RULE, text_color=TEXT, font=(SANS, 13), dropdown_font=(SANS, 13))
        self.history_menu.pack(side="left", padx=(0, 8))
        ctk.CTkButton(controls, text="New chat", width=110, height=36, corner_radius=10, fg_color="transparent", border_width=1, border_color=RULE, hover_color=RAISED, text_color=TEXT, font=(SANS, 13), command=self.new_chat).pack(side="left", padx=(0, 8))
        ctk.CTkButton(controls, text="Clear", width=80, height=36, corner_radius=10, fg_color="transparent", border_width=1, border_color=RULE, hover_color=RAISED, text_color=MUTED, font=(SANS, 13), command=self.clear_current).pack(side="left")
        self.chat_frame = ctk.CTkScrollableFrame(view, fg_color="transparent", corner_radius=0)
        self.chat_frame.pack(fill="both", expand=True, pady=(20, 18))
        input_frame = ctk.CTkFrame(view, fg_color=RAISED, corner_radius=14)
        input_frame.pack(fill="x")
        self.question_entry = ctk.CTkEntry(input_frame, placeholder_text="Ask a question about your documents", placeholder_text_color=FAINT, height=50, border_width=0, fg_color="transparent", text_color=TEXT, font=(SANS, 15))
        self.question_entry.pack(side="left", fill="x", expand=True, padx=(20, 12), pady=8)
        self.question_entry.bind("<Return>", lambda event: self.send_question())
        self.send_button = ctk.CTkButton(input_frame, text="Ask", width=96, height=40, corner_radius=10, command=self.send_question, fg_color=HIGHLIGHT, hover_color=HIGHLIGHT_HOVER, text_color=DESK, font=(SANS, 14, "bold"))
        self.send_button.pack(side="right", padx=10, pady=10)
        return view

    def build_insights(self):
        view = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(view, text="Document insights", font=(SERIF, 30), text_color=TEXT, anchor="w").pack(anchor="w")
        ctk.CTkLabel(view, text="Each tool asks a focused question about your documents and shows the result in the chat.", font=(SANS, 13), text_color=MUTED, anchor="w").pack(anchor="w", pady=(4, 24))
        grid = ctk.CTkFrame(view, fg_color="transparent")
        grid.pack(anchor="w")
        for index, (label, prompt) in enumerate(INSIGHTS):
            ctk.CTkButton(grid, text=label, width=240, height=92, corner_radius=14, fg_color=RAISED, hover_color=RULE, text_color=TEXT, font=(SERIF, 16), command=lambda p=prompt: self.ask(p)).grid(row=index // 3, column=index % 3, padx=10, pady=10)
        return view

    def build_settings(self):
        view = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(view, text="Settings", font=(SERIF, 30), text_color=TEXT, anchor="w").pack(anchor="w", pady=(0, 22))
        self.setting_row(view, "Theme", "Dark. The only theme in this version.")
        row = self.setting_row(view, "Font size", "Size of text in chat, answers and sources.")
        self.font_menu = ctk.CTkOptionMenu(row, values=list(FONT_SIZES), command=self.set_font_size, width=150, height=36, corner_radius=10, fg_color=SIDEBAR, button_color=RULE, button_hover_color=RULE, dropdown_fg_color=RAISED, dropdown_hover_color=RULE, text_color=TEXT, font=(SANS, 13), dropdown_font=(SANS, 13))
        self.font_menu.set(self.size_label())
        self.font_menu.pack(side="right", padx=20)
        row = self.setting_row(view, "Chat history", "Remove every conversation, including archived chats.")
        ctk.CTkButton(row, text="Clear chat history", width=170, height=36, corner_radius=10, fg_color="transparent", border_width=1, border_color=BAD, hover_color=RULE, text_color=BAD, font=(SANS, 13), command=self.clear_history).pack(side="right", padx=20)
        self.setting_row(view, "Model", "Gemini, used through your RAG pipeline.")
        self.setting_row(view, "Application", "SKIMMR 1.0. AI document intelligence built with CustomTkinter.")
        return view

    def setting_row(self, parent, title, detail):
        row = ctk.CTkFrame(parent, fg_color=RAISED, corner_radius=12)
        row.pack(fill="x", pady=6)
        text = ctk.CTkFrame(row, fg_color="transparent")
        text.pack(side="left", fill="x", expand=True, padx=20, pady=16)
        ctk.CTkLabel(text, text=title, font=(SANS, 14, "bold"), text_color=TEXT, anchor="w").pack(anchor="w")
        ctk.CTkLabel(text, text=detail, font=(SANS, 12), text_color=MUTED, anchor="w", justify="left", wraplength=560).pack(anchor="w", pady=(2, 0))
        return row

    def size_label(self):
        return next(label for label, size in FONT_SIZES.items() if size == self.font_size)

    def set_font_size(self, label):
        self.font_size = FONT_SIZES[label]
        self.render_chat()

    def refresh_all(self):
        self.refresh_home()
        self.refresh_documents()
        self.sidebar_status.configure(text=self.doc_summary())
        self.refresh_history_menu()
        self.render_chat()

    def has_ready(self):
        return any(d["status"] == "Ready" for d in self.documents)

    def is_processing(self):
        return any(d["status"] == "Processing" for d in self.documents)

    def doc_summary(self):
        processing = sum(d["status"] == "Processing" for d in self.documents)
        ready = sum(d["status"] == "Ready" for d in self.documents)
        failed = sum(d["status"] == "Failed" for d in self.documents)
        if processing:
            text = f"Processing {plural(processing, 'document')}"
        elif ready:
            text = f"{plural(ready, 'document')} ready for questions"
        else:
            text = "No documents ready yet"
        if failed:
            text = f"{text}, {failed} failed"
        return text

    def make_record(self, path):
        return {
            "path": path,
            "name": os.path.basename(path),
            "size": os.path.getsize(path) if os.path.exists(path) else 0,
            "pages": "Unknown",
            "uploaded": datetime.now().strftime("%d %b %Y"),
            "status": "Processing",
            "error": None,
            "new": True,
        }

    def upload_pdfs(self):
        paths = filedialog.askopenfilenames(filetypes=[("PDF files", "*.pdf")])
        if not paths:
            return
        self.add_documents(list(paths))
        self.show_page("documents")

    def open_recent(self, path):
        if not os.path.exists(path):
            messagebox.showerror("File not found", f"{os.path.basename(path)} is no longer at its location.")
            return
        if not any(d["path"] == path for d in self.documents):
            self.add_documents([path])
        self.show_page("documents")

    def add_documents(self, paths):
        if self.is_processing():
            messagebox.showinfo("SKIMMR", "Documents are still processing. Try again in a moment.")
            return
        known = {d["path"] for d in self.documents}
        fresh = [p for p in paths if p not in known]
        if not fresh:
            return
        records = [self.make_record(p) for p in fresh]
        self.documents.extend(records)
        for path in fresh:
            self.recent_paths = [path] + [p for p in self.recent_paths if p != path]
        self.recent_paths = self.recent_paths[:6]
        self.refresh_all()
        self.run_async(lambda: [inspect_pdf(p) for p in fresh], lambda ok, payload: self.on_inspected(records, ok, payload))

    def retry_document(self, path):
        if self.is_processing():
            messagebox.showinfo("SKIMMR", "Wait for processing to finish before retrying.")
            return
        record = next((d for d in self.documents if d["path"] == path), None)
        if record is None:
            return
        record["status"] = "Processing"
        record["error"] = None
        record["new"] = True
        record["size"] = os.path.getsize(path) if os.path.exists(path) else 0
        self.refresh_all()
        self.run_async(lambda: [inspect_pdf(path)], lambda ok, payload: self.on_inspected([record], ok, payload))

    def on_inspected(self, records, ok, payload):
        if ok:
            for record, (pages, error) in zip(records, payload):
                record["pages"] = pages if pages is not None else "Unknown"
                record["error"] = error
                record["status"] = "Failed" if error else "Processing"
        else:
            for record in records:
                record["status"] = "Failed"
                record["error"] = friendly_error(payload)
        if any(r["status"] == "Processing" for r in records):
            self.rebuild_store()
        else:
            self.refresh_all()

    def remove_document(self, path):
        if self.is_processing():
            messagebox.showinfo("SKIMMR", "Wait for processing to finish before removing a document.")
            return
        removed = next((d for d in self.documents if d["path"] == path), None)
        self.documents = [d for d in self.documents if d["path"] != path]
        if removed and removed["status"] == "Failed":
            self.refresh_all()
        else:
            self.rebuild_store()

    def rebuild_store(self):
        batch = [d for d in self.documents if d["status"] != "Failed"]
        if not batch:
            self.vector_store = None
            self.refresh_all()
            return
        for d in batch:
            d["status"] = "Processing"
        paths = [d["path"] for d in batch]
        self.refresh_all()
        self.run_async(lambda: build_rag_pipeline(paths), lambda ok, payload: self.on_build_done(batch, ok, payload))

    def on_build_done(self, batch, ok, payload):
        for d in batch:
            if ok:
                d["status"] = "Ready"
                d["error"] = None
            elif d.get("new"):
                d["status"] = "Failed"
                d["error"] = friendly_error(payload)
            else:
                d["status"] = "Ready"
            d["new"] = False
        if ok:
            previous = self.vector_store
            self.vector_store = payload
            if previous is not None and not self.pending:
                delete_vector_store(previous)
        elif any(d["status"] == "Failed" for d in batch):
            messagebox.showerror("SKIMMR", "Some documents could not be processed. Check the Documents page for the reason.")
        self.refresh_all()

    def run_async(self, work, done):
        results = queue.Queue()

        def runner():
            try:
                results.put((True, work()))
            except Exception as error:
                results.put((False, error))

        threading.Thread(target=runner, daemon=True).start()

        def poll():
            try:
                ok, payload = results.get_nowait()
            except queue.Empty:
                self.after(120, poll)
                return
            done(ok, payload)

        self.after(120, poll)

    def ask(self, prompt):
        self.show_page("chat")
        self.question_entry.delete(0, "end")
        self.question_entry.insert(0, prompt)
        self.broad_next = prompt in BROAD_PROMPTS
        self.send_question()

    def no_docs_message(self):
        if self.is_processing():
            return "Your documents are still processing. Ask again when their status shows Ready."
        if self.documents:
            return "None of your documents could be processed. Check the reasons on the Documents page, fix them, and retry."
        return "Upload a PDF first, then ask your question."

    def send_question(self):
        broad, self.broad_next = self.broad_next, False
        question = self.question_entry.get().strip()
        if not question or self.pending:
            return
        self.viewing = None
        if not self.has_ready():
            self.messages.append({"role": "note", "content": self.no_docs_message()})
            self.refresh_history_menu()
            self.render_chat()
            return
        history = [m for m in self.messages if m["role"] in ("user", "assistant")]
        self.question_entry.delete(0, "end")
        self.messages.append({"role": "user", "content": question})
        self.pending = True
        self.loading_step = 0
        self.anim_token += 1
        self.refresh_history_menu()
        self.render_chat()
        self.after(400, lambda token=self.anim_token: self.animate_loading(token))
        store = self.vector_store
        self.run_async(lambda: ask_question(store, question, history, k=10 if broad else 3), self.on_answer)

    def on_answer(self, ok, payload):
        self.pending = False
        if ok:
            answer, sources = normalize_answer(payload)
            self.messages.append({"role": "assistant", "content": answer, "sources": sources})
        else:
            self.messages.append({"role": "note", "content": f"No answer this time: {payload}. Check your connection and API key, then ask again."})
        self.render_chat()

    def animate_loading(self, token):
        if not self.pending or token != self.anim_token:
            return
        self.loading_step = (self.loading_step + 1) % 4
        if self.loading_label is not None:
            try:
                self.loading_label.configure(text="Thinking" + "." * self.loading_step)
            except tk.TclError:
                pass
        self.after(400, lambda: self.animate_loading(token))

    def history_labels(self):
        return ["Current chat"] + [f"{index + 1}. {archive['title']}" for index, archive in enumerate(self.archives)]

    def refresh_history_menu(self):
        labels = self.history_labels()
        self.history_menu.configure(values=labels)
        self.history_menu.set(labels[0] if self.viewing is None else labels[self.viewing + 1])

    def on_history_select(self, value):
        index = self.history_labels().index(value)
        self.viewing = None if index == 0 else index - 1
        self.refresh_history_menu()
        self.render_chat()

    def new_chat(self):
        if self.pending:
            return
        if any(m["role"] == "user" for m in self.messages):
            first = next(m["content"] for m in self.messages if m["role"] == "user")
            self.archives.append({"title": first[:30], "messages": self.messages})
        self.messages = []
        self.viewing = None
        self.refresh_history_menu()
        self.render_chat()

    def clear_current(self):
        if self.pending:
            return
        self.messages = []
        self.viewing = None
        self.refresh_history_menu()
        self.render_chat()

    def clear_history(self):
        if self.pending:
            return
        if not messagebox.askyesno("Clear chat history", "This removes every conversation, including archived chats. Continue?"):
            return
        self.messages = []
        self.archives = []
        self.viewing = None
        self.refresh_history_menu()
        self.render_chat()

    def render_chat(self):
        for widget in self.chat_frame.winfo_children():
            widget.destroy()
        self.loading_label = None
        viewing_archive = self.viewing is not None
        messages = self.archives[self.viewing]["messages"] if viewing_archive else self.messages
        if not messages and not self.pending:
            self.draw_empty()
        for message in messages:
            if message["role"] == "user":
                self.draw_question(message["content"])
            elif message["role"] == "assistant":
                self.draw_answer(message)
            else:
                self.draw_note(message["content"])
        if self.pending and not viewing_archive:
            self.draw_loading()
        self.chat_status.configure(text="Viewing an earlier chat" if viewing_archive else self.doc_summary())
        self.after(60, self.scroll_chat)

    def draw_empty(self):
        box = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        box.pack(expand=True, fill="both", pady=60)
        ctk.CTkLabel(box, text="Start with a question.", font=(SERIF, 22, "italic"), text_color=TEXT).pack()
        hint = "Ask anything about your documents, or start with one of these." if self.has_ready() else "Upload a PDF from the Documents page, then ask away."
        ctk.CTkLabel(box, text=hint, font=(SANS, 13), text_color=MUTED).pack(pady=(6, 22))
        for prompt in STARTERS:
            ctk.CTkButton(box, text=prompt, width=280, height=36, corner_radius=18, fg_color=RAISED, hover_color=RULE, text_color=TEXT, font=(SANS, 13), command=lambda p=prompt: self.ask(p)).pack(pady=4)

    def draw_question(self, text):
        row = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        row.pack(fill="x", pady=(14, 6))
        bubble = ctk.CTkFrame(row, fg_color=RAISED, corner_radius=14)
        bubble.pack(anchor="e")
        ctk.CTkLabel(bubble, text=text, font=(SANS, self.font_size), text_color=TEXT, justify="left", wraplength=520).pack(padx=18, pady=12)

    def draw_answer(self, message):
        row = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        row.pack(fill="x", pady=(6, 14))
        page = ctk.CTkFrame(row, fg_color=PAGE, corner_radius=6)
        page.pack(anchor="w", fill="x", padx=(0, 80))
        ctk.CTkLabel(page, text=clean_markdown(message["content"]), font=(SERIF, self.font_size), text_color=PAGE_INK, justify="left", anchor="w", wraplength=640).pack(anchor="w", padx=26, pady=(22, 14))
        sources = message.get("sources", [])
        if sources:
            ctk.CTkLabel(page, text="Sources", font=(SANS, 12, "bold"), text_color=PAGE_INK, anchor="w").pack(anchor="w", padx=26, pady=(0, 6))
            for source in sources:
                self.draw_source(page, source)
        actions = ctk.CTkFrame(page, fg_color="transparent")
        actions.pack(anchor="w", padx=26, pady=(8, 18))
        copy_button = ctk.CTkButton(actions, text="Copy answer", width=120, height=30, corner_radius=8, fg_color=PAGE_INK, hover_color=RULE, text_color=PAGE, font=(SANS, 12))
        copy_button.configure(command=lambda: self.copy_answer(clean_markdown(message["content"]), copy_button))
        copy_button.pack(side="left")

    def draw_source(self, parent, source):
        card = ctk.CTkFrame(parent, fg_color=SOURCE, corner_radius=8)
        card.pack(anchor="w", fill="x", padx=26, pady=4)
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=14, pady=(10, 4))
        ctk.CTkLabel(head, text=f"{source['name']}, page {source['page']}", font=(SANS, 12, "bold"), text_color=PAGE_INK, anchor="w").pack(side="left")
        ctk.CTkButton(head, text="Inspect source", width=120, height=28, corner_radius=7, fg_color=PAGE_INK, hover_color=RULE, text_color=PAGE, font=(SANS, 11), command=lambda s=source: self.inspect_source(s)).pack(side="right")
        text = source["text"]
        excerpt = (text[:240] + "...") if len(text) > 240 else text
        ctk.CTkLabel(card, text=excerpt or "No extracted text available.", font=(SANS, 12), text_color="#3A4560", justify="left", anchor="w", wraplength=560).pack(anchor="w", padx=14, pady=(0, 10))

    def inspect_source(self, source):
        window = ctk.CTkToplevel(self)
        window.title(f"{source['name']}, page {source['page']}")
        window.geometry("640x480")
        window.configure(fg_color=DESK)
        ctk.CTkLabel(window, text=f"{source['name']}, page {source['page']}", font=(SANS, 15, "bold"), text_color=TEXT, anchor="w").pack(anchor="w", padx=24, pady=(22, 12))
        box = ctk.CTkTextbox(window, fg_color=PAGE, text_color=PAGE_INK, font=(SERIF, self.font_size), corner_radius=8, wrap="word")
        box.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        box.insert("1.0", source["text"] or "No extracted text available.")
        box.configure(state="disabled")

    def copy_answer(self, text, button):
        self.clipboard_clear()
        self.clipboard_append(text)
        button.configure(text="Copied")
        self.after(1500, lambda: self.reset_copy(button))

    def reset_copy(self, button):
        try:
            button.configure(text="Copy answer")
        except tk.TclError:
            pass

    def draw_note(self, text):
        ctk.CTkLabel(self.chat_frame, text=text, font=(SANS, 13), text_color=MUTED, justify="left", anchor="w", wraplength=600).pack(anchor="w", padx=8, pady=10)

    def draw_loading(self):
        row = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        row.pack(fill="x", pady=(6, 14))
        page = ctk.CTkFrame(row, fg_color=PAGE, corner_radius=6)
        page.pack(anchor="w")
        self.loading_label = ctk.CTkLabel(page, text="Thinking", font=(SERIF, self.font_size), text_color=PAGE_INK)
        self.loading_label.pack(padx=26, pady=20)

    def scroll_chat(self):
        self.chat_frame.update_idletasks()
        self.chat_frame._parent_canvas.yview_moveto(1.0)


if __name__ == "__main__":
    app = SkimmrApp()
    app.mainloop()