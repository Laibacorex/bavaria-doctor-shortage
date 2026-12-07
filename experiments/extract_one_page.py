import pdfplumber

pdf = pdfplumber.open("data/raw/kvb_hausaerzte_2026.pdf")
print("Number of pages:", len(pdf.pages))

page = pdf.pages[321]
print(page.extract_text())
