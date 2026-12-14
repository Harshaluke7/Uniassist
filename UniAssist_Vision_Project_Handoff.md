# UniAssist Vision: Project Handoff

Paste this whole file at the start of a new chat, or attach it. It holds everything decided and built so far, so the new chat does not need the old one.

> **Suggested opening message for a new chat:**
> "Here is my project handoff document. Read it fully, then help me with: <your task>. Ask me for any file you need."

---

## 1. Who and what

- **Student project** for a **CVDV (Computer Vision and Data Visualization)** subject, 7th semester. Team name on the slides: **Nexus Bot** (Navadeep, Harsha, Yaswanth).
- **Base project:** **UniAssist**, an AI-powered university helpdesk chatbot (Streamlit). Sentence Transformer `all-MiniLM-L6-v2` embeds the query, cosine similarity retrieves an answer from a university knowledge base, and **Google Gemini** answers when similarity is below the threshold (0.4 in the user's code).
- **Lecturer's requirement:** extend UniAssist with **computer vision**.
- **Result:** **UniAssist Vision**, a multimodal campus complaint system: text and/or photo in, category, priority, location, department and suggested action out, stored and shown on an analytics dashboard.
- The user's own university data file is named "Manav Rachna Dataset" (Manav Rachna is likely their university). Its contents were never seen.
- The user works on **Windows with VS Code**, project folder `C:\Users\Lenovo\Documents\My Files\SEM-7\CVDV\CVDV_Project1`, with a `venv` folder. Files in that folder: `app` (their app.py), `embeddings.pkl`, `responses.pkl`, `texts.pkl`, `requirements`, `Manav Rachna Dataset`.
- At the time of the last conversation the user had a **presentation on Thursday** (they could not collect their own images) and needed a **literature review and design process** deck.

## 2. Key decisions made

| Decision | Choice | Reason |
|---|---|---|
| Project idea | Multimodal complaint management (text + image) | Combines NLP, CV and data visualization in one system; richest for evaluation |
| Rejected/optional ideas | Campus navigation by OCR, document OCR, crowd/occupancy detection, parking, lost-and-found | Weaker link to the chatbot, or need real camera data |
| Detector | YOLOv8n fine-tuned on public datasets | Small, fast, trainable on free Colab GPU |
| Broken furniture / equipment | No public labeled dataset found. Use YOLO to find the chair/bench, then **Gemini vision** to judge if it is broken ("detect-then-assess") | Honest limitation, presented as future work |
| Fusion | Rule-based (text category + best image issue, rescaled confidence, flag for review if they disagree) | Simple, explainable in a viva |
| Priority | Rule-based (keywords like spark/fire/shock = High, then per-issue defaults) | No training data for a learned model |
| Storage | **CSV + pandas** in `data/complaints.csv` | Matches the user's flowchart. The PPT architecture slide says **SQLite**, so one must be changed to match |
| Dashboard | Plotly + Pandas inside Streamlit | Interactive, professional |

## 3. System design

```
Student -> Select option
  |- ASK UNIASSIST: text query -> MiniLM embedding -> cosine similarity -> similarity >= threshold?
  |       YES -> knowledge base answer     NO -> Gemini fallback     -> chatbot answer
  |- ADD COMPLAINT: text + optional image -> image preprocessing -> YOLOv8 detection
          -> issue category (fusion with text classification) -> priority, location, department
          -> store in CSV/pandas -> analytics dashboard (Streamlit/Plotly) -> trends, categories, locations, status
```

Complaint categories: Cleanliness, Infrastructure, Electrical, Water, Hostel, Academic, Transport, Safety, IT / ERP, Other / General.

Text classification: cosine similarity between the complaint and 5 example sentences per category (examples are in `config.py`). Scores are rescaled (0.6 similarity is about full confidence) because cosine scores are not probabilities.

## 4. Datasets (public; all facts came from web searches, so verify license and counts on each page before citing)

| Class | Dataset | Notes |
|---|---|---|
| Garbage | **TACO** (about 1,500 images, 4,784 annotations; Roboflow copy CC BY 4.0) | Litter in the wild |
| Garbage / overflow | **Garbage Bin Status (GBS)**, Zenodo, 16,857 images, COCO format, labels: garbage, garbage_bin, overflow, 5.2 GB | Most useful, large |
| Overflowing bin | **WasteBinOverloadDetection** (Roboflow, 1,991 images, CC BY 4.0, classes bin_body and high_overload); **Garbage Bin Overflow Images** (Hugging Face, 1,974 images, unlabeled) | |
| Water leakage | **pipe-leak** (Roboflow, 641 images: crack, water, gas); **Pipe leakage** (120); **pipe leak behind wall** (18) | Small, combine several |
| Wall damage | **House-Wall-Damage** (algae, electrical_fault, peeling, spalling, wall_crack); **wall damage (RF100)** (461 images, CC BY 4.0, classes rotation levels); **Wall Dataset Training** (crack, mold, paint_defect) | Check class names match |
| Broken electronics | **Team KS** "Broken Electronic objects" (300), "broken laptop parts" (308), "damaged objects" (383); **CV DO** "Broken Electronic objects" (300) | Licenses not confirmed |
| Classroom objects | **MyClassroom_Dataset** (860 images: chairs, doors, benches, whiteboards); **detect_blackboard** (CC BY 4.0) | Locates objects, not damage |
| Broken furniture | **None found.** Chair datasets only contain intact chairs (e.g. chairs-detection, 1,599 images). Open-licence photos (Wikimedia Commons, Pexels, Unsplash, Pixabay) can serve as a small **test/sample set**, credited per image | Call it a "sample set", never a dataset. Do not present AI-generated images as real |

Plan: merge in Roboflow, remap to about 4 to 5 classes (garbage, overflowing bin, water leakage, wall crack), export in YOLOv8 format, then train with `train_yolo.py` in Colab (about 30 to 50 epochs of yolov8n). Fallback if training fails: use Roboflow-hosted models through `inference-sdk`. Report precision, recall, mAP and the confusion matrix from the plots YOLO generates.

## 5. Literature review (papers used; open each one before presenting claims about it)

**Slides' own paper list (from the user's deck):** civic complaint validation with YOLOv8/v11 (IEEE 2026), AI-Powered Civic Issue Reporting and Resolution (YOLOv8s + Qwen2.5, 32,960 images, 0.787 mAP@50), Automated Civic Infrastructure Complaint System, Civi-Snap, IR for IT support tickets (Sentence-BERT best at 78.7%), IT service desk ensemble classifiers, Smart Complaint and Feedback System Using NLP (2026), Automated Complaint Classification and Routing (2024), NLP Based Grievance Redressal System (2022, 95.8% accuracy).

**Free full-text links found:**

| Topic | Paper | Link |
|---|---|---|
| Civic | Adversarial Adaptation of Scene Graph Models for Understanding Civic Issues (WWW 2019) | https://arxiv.org/pdf/1901.10124 |
| Civic | CitySolution (SoftwareX 2024) | https://export.arxiv.org/pdf/2410.12882 |
| Civic | AI-Powered Smart Civic Issue Management System (RRRAI 2026) | https://www.atlantis-press.com/article/126026122.pdf |
| Waste | Optimizing Waste Management with Advanced Object Detection for Garbage Classification | https://arxiv.org/pdf/2410.09975v1 |
| Waste | Real-time intelligent garbage monitoring using YOLOv8 and YOLOv5 (Sci. Reports 2025) | https://pmc.ncbi.nlm.nih.gov/articles/PMC12062267 |
| Waste | YOLOG lightweight garbage detection (Sensors) | DOI 10.3390/s22197455 |
| Chatbot | Marcel: Conversational Agent for University Student Support | https://arxiv.org/html/2507.13937v2 |
| Chatbot | Fine-Tuning BERT for Domain-Specific QA (Limerick) | https://arxiv.org/pdf/2512.05179v1 |
| Chatbot | International Burch University retrieval chatbot | https://infoteh.etf.ues.rs.ba/zbornik/2026/radovi/306.pdf |
| Chatbot | ChatCVHT academic advising | https://vjol.info.vn/pnt/article/download/142191/116102/ |
| VLM damage | Quantized VLMs for Damage Assessment | https://arxiv.org/pdf/2603.26770 |
| VLM damage | RoadBench / RoadCLIP | https://arxiv.org/pdf/2507.17353v3 |
| VLM damage | DamageArbiter | https://arxiv.org/pdf/2603.14837 |
| VLM damage | GPT-4V and Gemini Pro on street view and built environments | https://www.arxiv.org/pdf/2408.12821 |
| Foundational (arXiv numbers from memory, **verify**) | YOLO 1506.02640, Sentence-BERT 1908.10084, CLIP 2103.00020, TACO 2003.06975 | arxiv.org/abs/<number> |

**Research gap (worded carefully):** most work covers one input type or one domain (image-only city complaint apps, or text-only university chatbots). Limited prior work joins a **university chatbot** with **image-based campus issue reporting** and an analytics dashboard. This was not an exhaustive survey, so say "limited prior work", not "none".

The deck's references slide lists 8 references plus the WWW 2019 paper and dataset sources. Several paper slides (IEEE 2026 framework, the two civic systems, Civi-Snap, Sentence-BERT retrieval, grievance redressal) **have no matching reference yet**: add real citations before presenting.

## 6. Deliverables produced (all in the outputs folder)

| File | What it is |
|---|---|
| `UniAssist_Literature_Review_Design.pptx` | 24-slide deck rebuilt from the user's Canva PDF (original: "Add a subheading.pdf"), calm dark slate background, lavender cards kept. Sections: Introduction, Literature Review (9 paper slides, comparison table, research gap, proposed solution), Design Process (overview, architecture, workflow, dataset and model, UI, evaluation), References, Thank you |
| `UniAssist_Editable_Flowchart.pptx` | Editable PowerPoint-shape flowchart (landscape, two lanes) |
| `UniAssist_Flowchart_edited_for_dark_slides.png` / `..._light_slides.png` | The user's own transparent flowchart image, with pale lines (dark slides) or dark lines (light slides) |
| `UniAssist_Flowchart_Transparent*.png` | Earlier transparent renders of the flowchart (superseded) |
| `uniassist_vision_merge.zip` | **The current code**, drop-in files for the user's existing folder (see below) |
| `uniassist_vision.zip` | First standalone version with my own rewritten chatbot (superseded) |
| This file and `UniAssist_Vision_Complete.zip` | Handoff and full bundle |

Known mismatch in the deck: the architecture slide and tests assume **SQLite**, while the flowchart and code use **CSV/Pandas**. Pick one.

## 7. Code (current version = `uniassist_vision_merge.zip`)

```
CVDV_Project1/
  app.py                  user's ORIGINAL chatbot page, patched in 3 places (see below)
  shared.py               cached loaders: get_sbert(), get_knowledge(), get_vision(), get_analyzer()
  style.py                shared CSS for the new pages
  config.py               categories + examples, campus LOCATIONS, YOLO label->issue rules,
                          priority rules, thresholds, Gemini model name
  complaint_logic.py      TextClassifier, extract_location, priority_for, fuse, build_letter, ComplaintAnalyzer
  vision_engine.py        YOLOv8 detect, label_to_issue, preprocess, Gemini furniture-condition check
  gemini_client.py        google-genai wrapper, never raises, returns (text, error)
  storage.py              CSV store, add_complaint, update_statuses, seed_demo_data, clear_demo
  dashboard.py            Plotly dashboard (KPIs, pie, bar, line, priority, status, confidence histogram, status editor)
  train_yolo.py           Colab script: fine-tune yolov8n, then copy best.pt to models/best.pt
  pages/1_Report_Issue.py   text + photo -> analysis -> Submit -> complaint letter
  pages/2_Computer_Vision.py upload image -> boxes and detections (for the viva)
  pages/3_Dashboard.py      calls dashboard.render()
  tests/test_logic.py     pure-logic tests (python tests/test_logic.py)
  requirements.txt  .env.example  README.md
  (user's own files stay: embeddings.pkl, responses.pkl, texts.pkl, venv)
```

**The 3 changes made to the user's `app.py`:**
1. `client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", ""))` (the key was hard-coded before).
2. `from dotenv import load_dotenv` / `load_dotenv()` added after `import logging`.
3. Model and pkl loading replaced by `from shared import get_sbert, get_knowledge` / `model_st = get_sbert()` / `embeddings, responses = get_knowledge()`.
Their chat logic, 0.4 threshold, `enhance_response`, `llm_response` (model `gemini-flash-latest`) and all CSS are untouched.

**Key behaviours:**
- Image issues are found when a YOLO class name matches a keyword in `config.LABEL_RULES` (overflow, garbage/trash/litter, leak/water/pipe, crack/wall/spalling, and so on). Bins themselves (`garbage_bin`, `bin_body`) are ignored.
- COCO furniture (chair, couch, bench, dining_table): the two largest are cropped and sent to Gemini, which returns JSON `{"broken": bool, "description": "..."}`.
- Fusion outcomes: "Text and image agree" (confidence boosted), "disagree" (needs review), "Image only", "Text only", "No clear signal".
- Demo rows are flagged `source="demo"` and can be removed from the dashboard.

**Tested in the sandbox:** syntax of all files, the logic tests, headless rendering of the three new pages (including the dashboard with 40 demo complaints). **Not tested:** the user's chat page (no `.pkl` files), real YOLO inference, real Gemini calls.

## 8. Setup on Windows / VS Code

1. Back up the old `app.py` as `app_backup.py`.
2. Extract the zip into the project folder so `app.py`, `shared.py` and the `pages` folder sit next to `embeddings.pkl`.
3. Copy `.env.example` to `.env` and set `GEMINI_API_KEY=<new key>` (optional `GEMINI_MODEL=gemini-flash-latest`).
4. Terminal (PowerShell blocks activation, so call the venv's Python directly):
   ```
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   .\venv\Scripts\python.exe -m streamlit run app.py
   ```
   (Alternative: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, or use Command Prompt and `venv\Scripts\activate`.)
5. First YOLO use downloads `yolov8n.pt`, so internet is needed once.

## 9. Known problems and fixes

- **Security: the Gemini API key was hard-coded in the user's original app.py.** It should be deleted in Google AI Studio and replaced. Never paste keys into code or chats.
- **User saw only the old chatbot, with no sidebar pages.** Probable cause: their CSS line `#MainMenu, footer, header { visibility: hidden; }` hides Streamlit's header, which holds the sidebar toggle. Fix: change it to `#MainMenu, footer { visibility: hidden; }`. Also try opening `http://localhost:8501/Report_Issue`, `/Computer_Vision`, `/Dashboard` directly (if "Page not found", the `pages` folder or the new `app.py` is in the wrong place; search `app.py` for `get_sbert` to confirm it is the new one). The outcome of this was never confirmed, so this is still open.
- Without `models/best.pt`, YOLO uses the generic COCO model and only finds chairs, benches and tables. Garbage, bins, leaks and wall cracks need the trained model.
- The dashboard has no login.
- The sample knowledge base in the first (superseded) zip was placeholder text; the user's real data lives in their `.pkl` files.

## 10. Open items / next steps

1. Confirm the new pages appear in the sidebar (see the CSS fix above).
2. Train YOLO (Roboflow merge, then `train_yolo.py` in Colab), put `best.pt` in `models/`, and check class names match `config.LABEL_RULES`.
3. Replace the guessed `LOCATIONS`, department names and category examples in `config.py` with the real campus ones.
4. Decide CSV versus SQLite and make the slides and code agree.
5. Add the missing references for the paper slides; verify the four foundational arXiv numbers.
6. Fill dataset licence and image-count cells on the dataset slide from each dataset's page.
7. Collect 30 to 40 test images (15 intact and 15 broken furniture) to report real accuracy for the Gemini-assessed class; optional CLIP zero-shot comparison.
8. Optional: report-quality evaluation (precision, recall, mAP, confusion matrix; NLP retrieval accuracy and similarity threshold analysis).

## 11. Style notes for the deck

The user wanted the Canva template layout kept (lavender rounded cards, title over four columns: Methodologies, Results, Advancements, Limitations) with a **subtle background**, not bright colours. Current palette: background deep slate (`#141A28` to `#22283E`), cards lavender `#C4A1FF`, accents muted teal `#8FD3E0` and violet `#6D5BC9`, fonts Georgia (headings) and Calibri (body).
