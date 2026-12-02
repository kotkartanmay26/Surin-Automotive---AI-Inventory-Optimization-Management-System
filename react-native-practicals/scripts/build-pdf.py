from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS = ROOT.parent / "Practical_Outputs"
PDF_PATH = ROOT.parent / "output" / "pdf" / "React_Native_Practicals_01-18.pdf"

TITLES = [
    "Student Profile", "Reusable Component with Props", "Attendance Counter with useState",
    "TextInput, Button and State", "Dynamic Course List", "Course Attendance Counter",
    "Bottom Tab Navigation", "Two-Screen Navigation", "Fetch Data with fetch()",
    "JSON Records with FlatList", "Fade-in Animation", "Replayable Button Animation",
    "Posts with FlatList", "API Loading and Error Handling", "Save Preferences with AsyncStorage",
    "Retrieve Stored User Data", "Expo Camera Permission", "Capture and Display Photo",
]


def font(size, bold=False):
    path = Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf")
    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.load_default()


def build_pdf():
    pages = []
    for index, title in enumerate(TITLES, 1):
        image_path = SCREENSHOTS / f"Practical_{index:02d}.png"
        if not image_path.exists():
            raise FileNotFoundError(f"Missing actual app screenshot: {image_path}")
        screenshot = Image.open(image_path).convert("RGB")
        page = Image.new("RGB", (760, 1510), "white")
        draw = ImageDraw.Draw(page)
        draw.text((42, 26), f"Practical {index:02d}", fill="#2857D5", font=font(26, True))
        draw.text((42, 63), title, fill="#14233B", font=font(21, True))
        draw.line((42, 103, 718, 103), fill="#DCE4F0", width=2)
        screenshot.thumbnail((676, 1340), Image.Resampling.LANCZOS)
        x = (page.width - screenshot.width) // 2
        y = 125 + (1340 - screenshot.height) // 2
        page.paste(screenshot, (x, y))
        draw.text((42, 1470), f"RN Practical Lab  |  {index} of 18", fill="#65748B", font=font(15))
        pages.append(page)
    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(PDF_PATH, "PDF", save_all=True, append_images=pages[1:], resolution=150)


def build_contact_sheet():
    cell_w, cell_h = 260, 590
    sheet = Image.new("RGB", (cell_w * 3, cell_h * 6), "#EAF0F8")
    draw = ImageDraw.Draw(sheet)
    for index, title in enumerate(TITLES, 1):
        image = Image.open(SCREENSHOTS / f"Practical_{index:02d}.png").convert("RGB")
        image.thumbnail((236, 520), Image.Resampling.LANCZOS)
        x0, y0 = ((index - 1) % 3) * cell_w, ((index - 1) // 3) * cell_h
        draw.text((x0 + 12, y0 + 8), f"{index:02d} · {title}", fill="#14233B", font=font(12, True))
        sheet.paste(image, (x0 + (cell_w - image.width) // 2, y0 + 44))
    sheet.save(SCREENSHOTS / "Contact_Sheet.png")


if __name__ == "__main__":
    build_pdf()
    build_contact_sheet()
    print(PDF_PATH)

