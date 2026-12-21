"""CV builder API: receives form data as JSON, returns a PDF. Nothing is stored."""
import base64, io, json
from http.server import BaseHTTPRequestHandler
from fpdf import FPDF

LIMIT = 3_000_000
NAVY, BLUE, WHITE, DARK = (15, 23, 42), (3, 105, 161), (255, 255, 255), (30, 41, 59)


def clean(value, size=1500):
    text = str(value or "")[:size].replace("\r", "")
    for old, new in {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "•": "-"}.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1").strip()


class CV(FPDF):
    layout = "classic"

    def header(self):
        if self.layout == "sidebar":
            self.set_fill_color(*NAVY)
            self.rect(0, 0, 68, 297, "F")


def text_block(pdf, text, size=10, color=DARK, style="", align="L"):
    pdf.set_font("Helvetica", style, size)
    pdf.set_text_color(*color)
    pdf.multi_cell(0, size * 0.5, text, align=align, new_x="LMARGIN", new_y="NEXT")


def section(pdf, title, body, color=BLUE, ink=DARK):
    if not body:
        return
    pdf.ln(4)
    if pdf.will_page_break(18):
        pdf.add_page()
    text_block(pdf, title.upper(), 11, color, "B")
    pdf.set_draw_color(*color)
    pdf.line(pdf.l_margin, pdf.get_y() + 1, pdf.w - pdf.r_margin, pdf.get_y() + 1)
    pdf.ln(3)
    text_block(pdf, body, 10, ink)


def build(data):
    d = {k: clean(data.get(k)) for k in ("summary", "education", "experience", "projects", "skills")}
    for k, n in (("name", 60), ("title", 80), ("email", 60), ("phone", 30), ("location", 60), ("links", 150)):
        d[k] = clean(data.get(k), n)
    if not d["name"]:
        raise ValueError("Please enter your name.")
    photo = None
    if data.get("photo"):
        photo = io.BytesIO(base64.b64decode(str(data["photo"]).split(",")[-1]))
    layout = data.get("layout")
    pdf = CV()
    pdf.layout = layout if layout in ("classic", "sidebar", "modern") else "classic"
    pdf.set_auto_page_break(True, 15)
    pdf.set_margins(18, 16, 18)
    pdf.add_page()
    contact = [d[k] for k in ("email", "phone", "location", "links") if d[k]]
    main = [("Profile", d["summary"]), ("Education", d["education"]),
            ("Experience", d["experience"]), ("Projects", d["projects"])]

    if pdf.layout == "sidebar":
        pdf.set_auto_page_break(False)
        pdf.set_margins(8, 16, 150)
        pdf.set_xy(8, 14)
        if photo:
            pdf.image(photo, x=15, y=14, w=38, h=46)
            pdf.set_y(66)
        section(pdf, "Contact", "\n".join(contact), (125, 211, 252), WHITE)
        section(pdf, "Skills", d["skills"][:600], (125, 211, 252), WHITE)
        pdf.page = 1
        pdf.set_auto_page_break(True, 15)
        pdf.set_margins(78, 16, 14)
        pdf.set_xy(78, 16)
        text_block(pdf, d["name"], 22, NAVY, "B")
        text_block(pdf, d["title"], 12, BLUE)
    else:
        modern = pdf.layout == "modern"
        if modern:
            pdf.set_fill_color(*NAVY)
            pdf.rect(0, 0, 210, 58, "F")
        if photo:
            pdf.image(photo, x=160, y=8 if modern else 14, w=32, h=40)
            pdf.set_right_margin(56)
        align = "L" if modern or photo else "C"
        text_block(pdf, d["name"], 22, WHITE if modern else NAVY, "B", align)
        text_block(pdf, d["title"], 12, (125, 211, 252) if modern else BLUE, "", align)
        pdf.ln(2)
        text_block(pdf, "  |  ".join(contact), 9, WHITE if modern else DARK, "", align)
        pdf.set_right_margin(18)
        pdf.set_y(max(pdf.get_y(), 60 if modern or photo else 0))
        main.append(("Skills", d["skills"]))

    for title, body in main:
        section(pdf, title, body)
    return bytes(pdf.output())


class handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= LIMIT:
                raise ValueError("The request is too large.")
            self.reply(200, build(json.loads(self.rfile.read(size))), "application/pdf")
        except ValueError as error:
            self.reply(400, str(error).encode(), "text/plain")
        except Exception:
            self.reply(500, b"Could not create the CV.", "text/plain")
