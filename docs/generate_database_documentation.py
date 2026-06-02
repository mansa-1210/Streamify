from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "database-documentation"
DOCX_PATH = OUT_DIR / "netflix_clone_database_documentation.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text, bold=False, color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_table_borders(table, color="DADCE0"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_table_width(table, width_dxa=9360):
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(width_dxa))


def style_table(table, header_fill="E8EEF5"):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    set_table_borders(table)
    set_table_width(table)
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9.5)
            if row_idx == 0:
                set_cell_shading(cell, header_fill)
                for run in cell.paragraphs[0].runs:
                    run.bold = True


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    return p


def add_body(doc, text):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.18
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    style_table(table, header_fill="F4F6F9")
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7F7F7")
    cell.text = ""
    for idx, line in enumerate(text.splitlines()):
        if idx:
            cell.add_paragraph()
        p = cell.paragraphs[-1]
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
    doc.add_paragraph()


def add_kv_table(doc, rows):
    table = doc.add_table(rows=1, cols=2)
    table.columns[0].width = Inches(1.75)
    table.columns[1].width = Inches(4.75)
    hdr = table.rows[0].cells
    set_cell_text(hdr[0], "Item", bold=True)
    set_cell_text(hdr[1], "Value / finding", bold=True)
    for key, value in rows:
        cells = table.add_row().cells
        set_cell_text(cells[0], key, bold=True)
        set_cell_text(cells[1], value)
    style_table(table)
    doc.add_paragraph()
    return table


def add_matrix_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    for idx, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[idx], h, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], value)
    style_table(table)
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Inches(width)
    doc.add_paragraph()
    return table


def configure_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.18

    for name, size, color in [
        ("Title", 24, "0B2545"),
        ("Heading 1", 16, "2E74B5"),
        ("Heading 2", 13, "2E74B5"),
        ("Heading 3", 12, "1F4D78"),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(10 if name != "Title" else 0)
        style.paragraph_format.space_after = Pt(6)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run("Netflix Clone Database Documentation")


def build_document():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)

    title = doc.add_paragraph(style="Title")
    title.add_run("Netflix Clone Database Documentation")
    subtitle = doc.add_paragraph()
    subtitle.add_run("React + Vite project audit of Firestore, authentication, local persistence, and TMDB usage").italic = True
    subtitle.paragraph_format.space_after = Pt(12)
    add_body(doc, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    add_heading(doc, "Executive Summary", 1)
    add_body(
        doc,
        "This documentation is based on the current project files in the workspace. The current codebase does not use an active Firebase dependency, does not initialize Firestore, and does not perform live Firestore reads or writes. The Firebase file is a compatibility stub, while user profile and My List data are stored in browser localStorage."
    )
    add_body(
        doc,
        "The earlier Firebase implementation is still inferable from project history and documentation snippets: signup created a Firebase Authentication user and wrote a Firestore document into a singular collection named user. That legacy/inferred schema is documented separately from the active implementation."
    )

    add_kv_table(doc, [
        ("Project runtime", "React + Vite single-page application"),
        ("Current database", "No active Firestore database access in source"),
        ("Current persistence", "localStorage keys: streamingUiDemoUser, streamingUiDemoMyList"),
        ("Firebase package", "Not present in current package.json dependencies"),
        ("Firebase source file", "src/firebase.js exports stub auth/db/login/signup/logout values"),
        ("TMDB usage", "Current source uses local cards_data and YouTube trailer keys; historical docs describe TMDB API usage"),
    ])

    add_heading(doc, "1. Firebase Firestore Collections", 1)
    add_heading(doc, "1.1 Active current Firestore schema", 2)
    add_body(doc, "No active Firestore collections are used by the current source code.")
    add_matrix_table(
        doc,
        ["Collection", "Status", "Evidence", "Fields"],
        [["None", "Active current implementation", "No getFirestore/addDoc/collection calls in src; firebase.js is a stub", "Not applicable"]],
        widths=[1.4, 1.8, 2.4, 0.9],
    )

    add_heading(doc, "1.2 Legacy / inferred Firestore schema", 2)
    add_body(
        doc,
        "The previous Firebase auth flow, visible in project history snippets, created a Firestore document using addDoc(collection(db, 'user'), ...). Because addDoc was used, Firestore generated the document ID automatically rather than using the Firebase Auth uid as the document ID."
    )
    add_matrix_table(
        doc,
        ["Collection", "Document ID", "Field", "Type", "Source / purpose"],
        [
            ["user", "Auto-generated", "uid", "string", "Firebase Authentication user uid"],
            ["user", "Auto-generated", "name", "string", "Display name collected during signup"],
            ["user", "Auto-generated", "authProvider", "string", "Static value: local"],
            ["user", "Auto-generated", "email", "string", "Email address used for Firebase Auth signup"],
        ],
        widths=[1.0, 1.25, 1.1, 0.8, 2.35],
    )

    add_heading(doc, "2. Firestore Schema", 1)
    add_code_block(
        doc,
        """Firestore (legacy/inferred)
└── user
    └── {autoGeneratedDocumentId}
        ├── uid: string
        ├── name: string
        ├── authProvider: "local"
        └── email: string""",
    )

    add_heading(doc, "3. Example JSON Documents", 1)
    add_heading(doc, "3.1 Legacy Firestore user document", 2)
    add_code_block(
        doc,
        """{
  "uid": "FIREBASE_AUTH_UID_123",
  "name": "Rakshitha",
  "authProvider": "local",
  "email": "rakshitha@example.com"
}""",
    )
    add_heading(doc, "3.2 Current localStorage demo profile", 2)
    add_code_block(
        doc,
        """// localStorage key: streamingUiDemoUser
{
  "username": "Rakshitha",
  "email": "rakshitha@example.com"
}""",
    )
    add_heading(doc, "3.3 Current localStorage My List", 2)
    add_code_block(
        doc,
        """// localStorage key: streamingUiDemoMyList
[
  {
    "id": "kung-fu-panda",
    "name": "Kung Fu Panda",
    "genre": "Animation, Action, Comedy",
    "year": "2008",
    "rating": "7.6/10",
    "duration": "1h 32m",
    "description": "A noodle-loving panda is unexpectedly chosen...",
    "trailerKey": "_inKs4eeHiI",
    "published_at": "2023-12-13",
    "trailerAvailable": true
  }
]""",
    )

    add_heading(doc, "4. Authentication Architecture", 1)
    add_heading(doc, "4.1 Current implementation", 2)
    add_body(
        doc,
        "The current application does not authenticate with Firebase. The Login page creates a demo profile by writing username and email to localStorage, then navigates to the home page. No password is collected or sent to a server."
    )
    add_matrix_table(
        doc,
        ["Step", "Component", "Storage / service", "Result"],
        [
            ["1", "Login.jsx", "localStorage", "Saves streamingUiDemoUser with username and email"],
            ["2", "Navbar.jsx", "localStorage", "Reads streamingUiDemoUser to display profile badge/dropdown"],
            ["3", "Navbar.jsx", "localStorage", "Logout removes streamingUiDemoUser and navigates to /login"],
        ],
        widths=[0.5, 1.5, 1.5, 3.0],
    )
    add_heading(doc, "4.2 Legacy Firebase flow", 2)
    add_body(
        doc,
        "The legacy Firebase flow used email/password authentication. Signup created a Firebase Auth account, then wrote a user profile document to Firestore. Login authenticated with Firebase Auth. App-level auth state observation redirected unauthenticated users to /login."
    )
    add_code_block(
        doc,
        """Legacy signup flow
1. User enters name, email, password in Login.jsx
2. signup(name, email, password) calls createUserWithEmailAndPassword(auth, email, password)
3. Firebase Auth returns res.user with uid
4. addDoc(collection(db, "user"), { uid, name, authProvider: "local", email })
5. App navigates to the home route

Legacy login flow
1. User enters email and password
2. login(email, password) calls signInWithEmailAndPassword(auth, email, password)
3. onAuthStateChanged(auth, callback) updates app state
4. Authenticated users can access protected routes""",
    )

    add_heading(doc, "5. ER Diagram / Relationship Explanation", 1)
    add_body(
        doc,
        "The legacy Firestore model had one primary relationship: a Firebase Authentication user corresponded to one profile document in the user collection. Because addDoc generated a random document ID, the relationship was maintained by the uid field rather than by the Firestore document ID."
    )
    add_code_block(
        doc,
        """Legacy Firebase relationship

Firebase Authentication
┌──────────────────────────┐
│ Auth User                │
│ uid                      │
│ email                    │
└──────────────┬───────────┘
               │ uid copied into Firestore profile
               ▼
Firestore
┌──────────────────────────┐
│ user/{autoDocId}         │
│ uid                      │
│ name                     │
│ authProvider             │
│ email                    │
└──────────────────────────┘

Current implementation
┌──────────────────────────┐
│ Browser localStorage     │
│ streamingUiDemoUser      │
│ streamingUiDemoMyList    │
└──────────────────────────┘""",
    )

    add_heading(doc, "6. Components That Access Data", 1)
    add_matrix_table(
        doc,
        ["Component / file", "Current data access", "Legacy Firebase access", "Notes"],
        [
            ["src/pages/Login/Login.jsx", "Writes streamingUiDemoUser to localStorage", "Previously called login/signup helpers", "Current demo profile is browser-only"],
            ["src/components/Navbar/Navbar.jsx", "Reads/removes streamingUiDemoUser", "Previously called logout helper", "Displays profile badge and dropdown"],
            ["src/pages/Home/Home.jsx", "Reads/writes streamingUiDemoMyList", "None", "Owns My List state and persistence"],
            ["src/components/MyList/MyList.jsx", "Receives movies via props", "None", "Presentation-only grid"],
            ["src/components/TitileCards/TitleCards.jsx", "Receives list state/actions via props", "None", "Uses local cards_data"],
            ["src/components/MovieModal/MovieModal.jsx", "Receives selected movie/list actions via props", "None", "Presentation and action buttons"],
            ["src/pages/Player/Player.jsx", "Reads local cards_data and route state", "Historical Player fetched TMDB videos", "Current trailers use stored YouTube keys"],
            ["src/firebase.js", "Stub exports only", "Previously initialized Firebase Auth/Firestore", "No active db calls"],
        ],
        widths=[1.7, 1.75, 1.6, 1.45],
    )

    add_heading(doc, "7. TMDB API Integration Explanation", 1)
    add_body(
        doc,
        "Current source code does not call the TMDB API. Movie rows are driven by src/assets/cards/Cards_data.js, which stores local image imports, titles, metadata, and YouTube trailer keys. The current video player embeds trusted YouTube no-cookie URLs."
    )
    add_body(
        doc,
        "Historical project documentation describes a TMDB integration that fetched videos from endpoints like https://api.themoviedb.org/3/movie/{id}/videos?language=en-US using a Bearer token. That integration is not active in the current source."
    )
    add_matrix_table(
        doc,
        ["Area", "Current behavior", "Historical / intended behavior"],
        [
            ["Movie catalog", "Local cards_data array", "TMDB movie category endpoints"],
            ["Trailer lookup", "Local trailerKey on each card", "TMDB /videos endpoint"],
            ["Images", "Local imported JPG assets", "TMDB image CDN paths"],
            ["Credentials", "No TMDB token in current source", "Bearer token in config.js historically"],
        ],
        widths=[1.3, 2.45, 2.75],
    )

    add_heading(doc, "8. Data Dictionary", 1)
    add_matrix_table(
        doc,
        ["Entity", "Field", "Type", "Required", "Description"],
        [
            ["User profile (current)", "username", "string", "Yes", "Display name shown in navbar profile badge"],
            ["User profile (current)", "email", "string", "Yes", "Demo email displayed in profile dropdown"],
            ["My List movie (current)", "id", "string", "Yes", "Stable slug generated from movie name or explicit id"],
            ["My List movie (current)", "name", "string", "Yes", "Movie/show title"],
            ["My List movie (current)", "image", "asset URL", "Yes", "Bundled card image or hero banner"],
            ["My List movie (current)", "genre", "string", "No", "Display genre text"],
            ["My List movie (current)", "year", "string", "No", "Release year"],
            ["My List movie (current)", "rating", "string", "No", "Display rating"],
            ["My List movie (current)", "duration", "string", "No", "Runtime or season count"],
            ["My List movie (current)", "description", "string", "No", "Modal description"],
            ["My List movie (current)", "trailerKey", "string", "No", "YouTube video ID"],
            ["Firestore user (legacy)", "uid", "string", "Yes", "Firebase Auth uid"],
            ["Firestore user (legacy)", "name", "string", "Yes", "Signup display name"],
            ["Firestore user (legacy)", "authProvider", "string", "Yes", "Auth provider label, usually local"],
            ["Firestore user (legacy)", "email", "string", "Yes", "Signup email"],
        ],
        widths=[1.45, 1.25, 0.85, 0.7, 2.25],
    )

    add_heading(doc, "9. Recommendations", 1)
    add_bullet(doc, "If Firebase is reintroduced, store users under users/{uid} rather than user/{autoDocId} to make lookups deterministic.")
    add_bullet(doc, "Never store plaintext passwords in Firestore or localStorage. Firebase Auth manages password credentials internally.")
    add_bullet(doc, "Move any TMDB token to server-side API routes or protected environment variables; do not expose long-lived tokens in client source.")
    add_bullet(doc, "Add createdAt and updatedAt timestamps to profile documents if Firestore is used again.")
    add_bullet(doc, "Consider a users/{uid}/myList/{movieId} subcollection for authenticated persistent watchlists.")

    add_heading(doc, "10. Suggested Firebase Schema If Re-enabled", 1)
    add_code_block(
        doc,
        """users/{uid}
{
  "uid": "FIREBASE_AUTH_UID_123",
  "displayName": "Rakshitha",
  "email": "rakshitha@example.com",
  "authProvider": "password",
  "createdAt": "<serverTimestamp>",
  "updatedAt": "<serverTimestamp>"
}

users/{uid}/myList/{movieId}
{
  "movieId": "kung-fu-panda",
  "name": "Kung Fu Panda",
  "genre": "Animation, Action, Comedy",
  "year": "2008",
  "rating": "7.6/10",
  "duration": "1h 32m",
  "trailerKey": "_inKs4eeHiI",
  "addedAt": "<serverTimestamp>"
}""",
    )

    doc.add_page_break()
    add_heading(doc, "Appendix A: Audit Evidence", 1)
    add_matrix_table(
        doc,
        ["Finding", "Evidence"],
        [
            ["No Firebase dependency", "package.json dependencies contain react, react-dom, react-router-dom only"],
            ["No active Firestore calls", "Source search found no addDoc/getFirestore/collection calls in src"],
            ["Firebase compatibility stub", "src/firebase.js exports auth = null and db = null"],
            ["Profile persistence", "Login.jsx writes streamingUiDemoUser; Navbar.jsx reads/removes it"],
            ["My List persistence", "Home.jsx reads/writes streamingUiDemoMyList"],
            ["TMDB inactive", "Player.jsx uses cards_data and YouTube no-cookie embeds"],
        ],
        widths=[2.0, 4.5],
    )

    doc.save(DOCX_PATH)
    return DOCX_PATH


if __name__ == "__main__":
    print(build_document())
