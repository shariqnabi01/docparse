from pathlib import Path
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont

EXAMPLES_DIR = Path(__file__).parent.parent / "examples"
EXAMPLES_DIR.mkdir(exist_ok=True)

# --- Generate sample PDF with a table ---
pdf_path = EXAMPLES_DIR / "sample.pdf"
pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)
pdf.cell(0, 10, "Sample PDF Table", ln=True, align="C")
pdf.ln(10)

# Table data
data = [
    ["Name", "Age", "City"],
    ["Alice", "30", "New York"],
    ["Bob", "25", "London"],
    ["Charlie", "35", "Paris"]
]

for row in data:
    pdf.cell(40, 10, row[0], 1)
    pdf.cell(30, 10, row[1], 1)
    pdf.cell(50, 10, row[2], 1)
    pdf.ln()
pdf.output(str(pdf_path))
print(f"Sample PDF generated at {pdf_path}")

# --- Generate sample image for OCR ---
img_path = EXAMPLES_DIR / "sample_image.png"
img = Image.new("RGB", (400, 100), color=(255, 255, 255))
draw = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("arial.ttf", 20)
except:
    font = ImageFont.load_default()
draw.text((10, 30), "Hello OCR! This is a test.", fill=(0, 0, 0), font=font)
img.save(img_path)
print(f"Sample image generated at {img_path}")
