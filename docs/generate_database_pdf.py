from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    KeepTogether,
    LongTable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "database-documentation"
PDF_PATH = OUT_DIR / "netflix_clone_database_documentation.pdf"


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleCustom",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#0B2545"),
            spaceAfter=8,
            alignment=TA_LEFT,
        ),
        "subtitle": ParagraphStyle(
            "SubtitleCustom",
            parent=base["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=10.5,
            leading=14,
            textColor=colors.HexColor("#555555"),
            spaceAfter=14,
        ),
        "h1": ParagraphStyle(
            "Heading1Custom",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=19,
            textColor=colors.HexColor("#2E74B5"),
            spaceBefore=14,
            spaceAfter=7,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "Heading2Custom",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=colors.HexColor("#1F4D78"),
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "BodyCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#111111"),
            spaceAfter=7,
        ),
        "small": ParagraphStyle(
            "SmallCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.3,
            leading=10.5,
            textColor=colors.HexColor("#111111"),
        ),
        "th": ParagraphStyle(
            "TableHeader",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#111111"),
            alignment=TA_LEFT,
        ),
        "td": ParagraphStyle(
            "TableCell",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9.3,
            textColor=colors.HexColor("#111111"),
            alignment=TA_LEFT,
        ),
        "code": ParagraphStyle(
            "CodeCustom",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.6,
            leading=9.4,
            textColor=colors.HexColor("#111111"),
            backColor=colors.HexColor("#F7F7F7"),
            borderColor=colors.HexColor("#DADCE0"),
            borderWidth=0.5,
            borderPadding=7,
            spaceBefore=4,
            spaceAfter=10,
        ),
    }


S = styles()


def p(text, style="body"):
    return Paragraph(text, S[style])


def heading(text, level=1):
    return Paragraph(text, S["h1" if level == 1 else "h2"])


def code(text):
    return Preformatted(text, S["code"], maxLineLength=86)


def bullet(text):
    return Paragraph(f"- {text}", S["body"])


def table(headers, rows, widths):
    data = [[Paragraph(h, S["th"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(cell), S["td"]) for cell in row])
    tbl = LongTable(data, colWidths=[w * inch for w in widths], repeatRows=1, hAlign="LEFT")
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#DADCE0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return [tbl, Spacer(1, 9)]


def kv(rows):
    return table(["Item", "Value / finding"], rows, [1.55, 4.95])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(inch, 0.52 * inch, "Netflix Clone Database Documentation")
    canvas.drawRightString(7.5 * inch, 0.52 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=LETTER,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=0.82 * inch,
        bottomMargin=0.78 * inch,
    )
    story = []

    story += [
        p("Netflix Clone Database Documentation", "title"),
        p("React + Vite project audit of Firestore, authentication, local persistence, and TMDB usage", "subtitle"),
        p(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", "small"),
        Spacer(1, 8),
        heading("Executive Summary"),
        p("This documentation is based on the current project files in the workspace. The current codebase does not use an active Firebase dependency, does not initialize Firestore, and does not perform live Firestore reads or writes. The Firebase file is a compatibility stub, while user profile and My List data are stored in browser localStorage."),
        p("The earlier Firebase implementation is still inferable from project history and documentation snippets: signup created a Firebase Authentication user and wrote a Firestore document into a singular collection named user. That legacy/inferred schema is documented separately from the active implementation."),
    ]
    story += kv([
        ("Project runtime", "React + Vite single-page application"),
        ("Current database", "No active Firestore database access in source"),
        ("Current persistence", "localStorage keys: streamingUiDemoUser, streamingUiDemoMyList"),
        ("Firebase package", "Not present in current package.json dependencies"),
        ("Firebase source file", "src/firebase.js exports stub auth/db/login/signup/logout values"),
        ("TMDB usage", "Current source uses local cards_data and YouTube trailer keys; historical docs describe TMDB API usage"),
    ])

    story += [heading("1. Firebase Firestore Collections"), heading("1.1 Active current Firestore schema", 2), p("No active Firestore collections are used by the current source code.")]
    story += table(["Collection", "Status", "Evidence", "Fields"], [["None", "Active current implementation", "No getFirestore/addDoc/collection calls in src; firebase.js is a stub", "Not applicable"]], [1.0, 1.5, 3.1, 0.9])

    story += [heading("1.2 Legacy / inferred Firestore schema", 2), p("The previous Firebase auth flow, visible in project history snippets, created a Firestore document using addDoc(collection(db, 'user'), ...). Because addDoc was used, Firestore generated the document ID automatically rather than using the Firebase Auth uid as the document ID.")]
    story += table(
        ["Collection", "Document ID", "Field", "Type", "Source / purpose"],
        [
            ["user", "Auto-generated", "uid", "string", "Firebase Authentication user uid"],
            ["user", "Auto-generated", "name", "string", "Display name collected during signup"],
            ["user", "Auto-generated", "authProvider", "string", "Static value: local"],
            ["user", "Auto-generated", "email", "string", "Email address used for Firebase Auth signup"],
        ],
        [0.8, 1.1, 1.0, 0.7, 2.9],
    )

    story += [heading("2. Firestore Schema")]
    story += [code("""Firestore (legacy/inferred)
└── user
    └── {autoGeneratedDocumentId}
        ├── uid: string
        ├── name: string
        ├── authProvider: "local"
        └── email: string""")]

    story += [heading("3. Example JSON Documents"), heading("3.1 Legacy Firestore user document", 2)]
    story += [code("""{
  "uid": "FIREBASE_AUTH_UID_123",
  "name": "Rakshitha",
  "authProvider": "local",
  "email": "rakshitha@example.com"
}""")]
    story += [heading("3.2 Current localStorage demo profile", 2), code("""// localStorage key: streamingUiDemoUser
{
  "username": "Rakshitha",
  "email": "rakshitha@example.com"
}""")]
    story += [heading("3.3 Current localStorage My List", 2), code("""// localStorage key: streamingUiDemoMyList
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
]""")]

    story += [heading("4. Authentication Architecture"), heading("4.1 Current implementation", 2), p("The current application does not authenticate with Firebase. The Login page creates a demo profile by writing username and email to localStorage, then navigates to the home page. No password is collected or sent to a server.")]
    story += table(
        ["Step", "Component", "Storage / service", "Result"],
        [
            ["1", "Login.jsx", "localStorage", "Saves streamingUiDemoUser with username and email"],
            ["2", "Navbar.jsx", "localStorage", "Reads streamingUiDemoUser to display profile badge/dropdown"],
            ["3", "Navbar.jsx", "localStorage", "Logout removes streamingUiDemoUser and navigates to /login"],
        ],
        [0.45, 1.25, 1.35, 3.45],
    )
    story += [heading("4.2 Legacy Firebase flow", 2), p("The legacy Firebase flow used email/password authentication. Signup created a Firebase Auth account, then wrote a user profile document to Firestore. Login authenticated with Firebase Auth. App-level auth state observation redirected unauthenticated users to /login.")]
    story += [code("""Legacy signup flow
1. User enters name, email, password in Login.jsx
2. signup(name, email, password) calls createUserWithEmailAndPassword(auth, email, password)
3. Firebase Auth returns res.user with uid
4. addDoc(collection(db, "user"), { uid, name, authProvider: "local", email })
5. App navigates to the home route

Legacy login flow
1. User enters email and password
2. login(email, password) calls signInWithEmailAndPassword(auth, email, password)
3. onAuthStateChanged(auth, callback) updates app state
4. Authenticated users can access protected routes""")]

    story += [heading("5. ER Diagram / Relationship Explanation"), p("The legacy Firestore model had one primary relationship: a Firebase Authentication user corresponded to one profile document in the user collection. Because addDoc generated a random document ID, the relationship was maintained by the uid field rather than by the Firestore document ID.")]
    story += [code("""Legacy Firebase relationship

Firebase Authentication
+--------------------------+
| Auth User                |
| uid                      |
| email                    |
+------------+-------------+
             | uid copied into Firestore profile
             v
Firestore
+--------------------------+
| user/{autoDocId}         |
| uid                      |
| name                     |
| authProvider             |
| email                    |
+--------------------------+

Current implementation
+--------------------------+
| Browser localStorage     |
| streamingUiDemoUser      |
| streamingUiDemoMyList    |
+--------------------------+""")]

    story += [heading("6. Components That Access Data")]
    story += table(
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
        [1.55, 1.75, 1.55, 1.65],
    )

    story += [heading("7. TMDB API Integration Explanation"), p("Current source code does not call the TMDB API. Movie rows are driven by src/assets/cards/Cards_data.js, which stores local image imports, titles, metadata, and YouTube trailer keys. The current video player embeds trusted YouTube no-cookie URLs."), p("Historical project documentation describes a TMDB integration that fetched videos from endpoints like https://api.themoviedb.org/3/movie/{id}/videos?language=en-US using a Bearer token. That integration is not active in the current source.")]
    story += table(
        ["Area", "Current behavior", "Historical / intended behavior"],
        [
            ["Movie catalog", "Local cards_data array", "TMDB movie category endpoints"],
            ["Trailer lookup", "Local trailerKey on each card", "TMDB /videos endpoint"],
            ["Images", "Local imported JPG assets", "TMDB image CDN paths"],
            ["Credentials", "No TMDB token in current source", "Bearer token in config.js historically"],
        ],
        [1.25, 2.45, 2.8],
    )

    story += [heading("8. Data Dictionary")]
    story += table(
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
        [1.45, 1.1, 0.75, 0.65, 2.55],
    )

    story += [heading("9. Recommendations")]
    for item in [
        "If Firebase is reintroduced, store users under users/{uid} rather than user/{autoDocId} to make lookups deterministic.",
        "Never store plaintext passwords in Firestore or localStorage. Firebase Auth manages password credentials internally.",
        "Move any TMDB token to server-side API routes or protected environment variables; do not expose long-lived tokens in client source.",
        "Add createdAt and updatedAt timestamps to profile documents if Firestore is used again.",
        "Consider a users/{uid}/myList/{movieId} subcollection for authenticated persistent watchlists.",
    ]:
        story.append(bullet(item))

    story += [heading("10. Suggested Firebase Schema If Re-enabled")]
    story += [code("""users/{uid}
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
}""")]

    story += [PageBreak(), heading("Appendix A: Audit Evidence")]
    story += table(
        ["Finding", "Evidence"],
        [
            ["No Firebase dependency", "package.json dependencies contain react, react-dom, react-router-dom only"],
            ["No active Firestore calls", "Source search found no addDoc/getFirestore/collection calls in src"],
            ["Firebase compatibility stub", "src/firebase.js exports auth = null and db = null"],
            ["Profile persistence", "Login.jsx writes streamingUiDemoUser; Navbar.jsx reads/removes it"],
            ["My List persistence", "Home.jsx reads/writes streamingUiDemoMyList"],
            ["TMDB inactive", "Player.jsx uses cards_data and YouTube no-cookie embeds"],
        ],
        [2.0, 4.5],
    )

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return PDF_PATH


if __name__ == "__main__":
    print(build_pdf())
