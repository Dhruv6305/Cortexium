import os
import re
from fpdf import FPDF

class InterviewGuidePDF(FPDF):
    def __init__(self):
        super().__init__(orientation='P', unit='mm', format='A4')
        self.set_auto_page_break(auto=True, margin=18)
        
        # Load Windows TrueType fonts for full UTF-8 unicode support
        font_regular = r"C:\Windows\Fonts\segoeui.ttf"
        font_bold = r"C:\Windows\Fonts\segoeuib.ttf"
        font_italic = r"C:\Windows\Fonts\segoeuii.ttf"
        
        if not os.path.exists(font_regular):
            font_regular = r"C:\Windows\Fonts\arial.ttf"
            font_bold = r"C:\Windows\Fonts\arialbd.ttf"
            font_italic = r"C:\Windows\Fonts\ariali.ttf"

        self.add_font("UIFont", "", font_regular)
        self.add_font("UIFont", "B", font_bold)
        self.add_font("UIFont", "I", font_italic)
        self.set_font("UIFont", "", 10)

    def header(self):
        if self.page_no() == 1:
            return  # Suppress running header on title page
        self.set_font("UIFont", "I", 8)
        self.set_text_color(120, 130, 140)
        self.cell(0, 8, "CORTEXIUM — Technical Project Analysis & Interview Preparation Guide", 0, 0, 'L')
        self.cell(0, 8, "MathCo AI Analyst Role", 0, 1, 'R')
        self.set_draw_color(220, 225, 230)
        self.set_line_width(0.3)
        self.line(15, 17, 195, 17)
        self.ln(4)

    def footer(self):
        self.set_y(-14)
        self.set_font("UIFont", "", 8)
        self.set_text_color(130, 140, 150)
        self.cell(0, 8, f"Page {self.page_no()} of {{nb}}", 0, 0, 'C')

def clean_markdown_text(text):
    """Strip or simplify complex markdown formatting for clean PDF rendering."""
    # Replace math KaTeX delimiters
    text = re.sub(r'\$\$(.*?)\$\$', r'\1', text)
    text = re.sub(r'\$(.*?)\$', r'\1', text)
    # Simplify bold and italic markers
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    # Replace backticks
    text = re.sub(r'`(.*?)`', r"'\1'", text)
    # Replace links [text](url) -> text (url)
    text = re.sub(r'\[(.*?)\]\((.*?)\)', r'\1', text)
    return text.strip()

def build_pdf(md_file_path, output_pdf_path):
    print(f"Reading: {md_file_path}")
    with open(md_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    pdf = InterviewGuidePDF()
    pdf.alias_nb_pages()
    pdf.set_margins(15, 15, 15)
    pdf.add_page()

    in_code_block = False
    in_table = False
    table_rows = []

    def flush_table():
        nonlocal in_table, table_rows
        if not table_rows:
            in_table = False
            return
        
        pdf.ln(2)
        # Determine number of columns
        num_cols = max(len(row) for row in table_rows)
        # Calculate column widths to fit ~180mm printable width
        available_width = 180.0
        col_width = available_width / num_cols
        
        # If 2 columns: 50mm, 130mm
        if num_cols == 2:
            col_widths = [50.0, 130.0]
        elif num_cols == 3:
            col_widths = [45.0, 50.0, 85.0]
        elif num_cols == 4:
            col_widths = [35.0, 30.0, 55.0, 60.0]
        else:
            col_widths = [available_width / num_cols] * num_cols

        for row_idx, row in enumerate(table_rows):
            # Pad row if missing columns
            while len(row) < num_cols:
                row.append("")
            
            is_header = (row_idx == 0)
            if is_header:
                pdf.set_font("UIFont", "B", 8.5)
                pdf.set_fill_color(235, 240, 248)
                pdf.set_text_color(25, 45, 80)
            else:
                pdf.set_font("UIFont", "", 8)
                bg_color = (250, 252, 255) if row_idx % 2 == 1 else (255, 255, 255)
                pdf.set_fill_color(*bg_color)
                pdf.set_text_color(40, 45, 50)

            # Calculate required height for multi-line cells
            max_h = 6
            cleaned_cells = [clean_markdown_text(c) for c in row]
            
            # Draw row cells using multi_cell simulation or single cell with ellipsis
            # To ensure clean layout, compute maximum text length
            y_start = pdf.get_y()
            if y_start > 265:
                pdf.add_page()
                y_start = pdf.get_y()
                
            for c_idx, text in enumerate(cleaned_cells):
                w = col_widths[c_idx]
                pdf.cell(w, max_h, text[:65], border=1, fill=True)
            pdf.ln(max_h)

        pdf.ln(3)
        table_rows = []
        in_table = False

    for line_raw in lines:
        line = line_raw.rstrip('\r\n')

        # Code block toggle
        if line.startswith('```'):
            if in_table:
                flush_table()
            in_code_block = not in_code_block
            continue

        if in_code_block:
            # Code line
            if pdf.get_y() > 270:
                pdf.add_page()
            pdf.set_font("Courier", "", 8)
            pdf.set_fill_color(244, 246, 248)
            pdf.set_text_color(50, 50, 60)
            clean_code = line.replace('\t', '    ')
            pdf.cell(180, 4.5, f"  {clean_code[:95]}", border=0, ln=1, fill=True)
            continue

        # Markdown tables
        if line.startswith('|') and line.endswith('|'):
            # Table separator line: | :--- | :--- |
            if re.match(r'^\|[\s\-:]+(\|[\s\-:]+)+\|$', line):
                continue
            cells = [c.strip() for c in line.split('|')[1:-1]]
            table_rows.append(cells)
            in_table = True
            continue
        elif in_table:
            flush_table()

        # Empty lines
        if not line.strip():
            pdf.ln(2)
            continue

        # Horizontal Rule
        if line.strip() in ['---', '***', '___']:
            if pdf.get_y() > 270:
                pdf.add_page()
            pdf.ln(2)
            pdf.set_draw_color(210, 218, 225)
            pdf.set_line_width(0.3)
            pdf.line(15, pdf.get_y(), 195, pdf.get_y())
            pdf.ln(3)
            continue

        # Headers
        if line.startswith('# '):
            pdf.add_page() if pdf.page_no() > 1 else None
            title_text = clean_markdown_text(line[2:])
            pdf.set_font("UIFont", "B", 18)
            pdf.set_text_color(16, 44, 87)
            pdf.multi_cell(180, 8, title_text)
            pdf.ln(2)
            pdf.set_draw_color(53, 95, 142)
            pdf.set_line_width(0.8)
            pdf.line(15, pdf.get_y(), 195, pdf.get_y())
            pdf.ln(4)
            continue

        if line.startswith('## '):
            if pdf.get_y() > 245:
                pdf.add_page()
            h2_text = clean_markdown_text(line[3:])
            pdf.ln(3)
            pdf.set_font("UIFont", "B", 13)
            pdf.set_text_color(24, 76, 120)
            pdf.multi_cell(180, 6.5, h2_text)
            pdf.ln(1)
            pdf.set_draw_color(180, 200, 220)
            pdf.set_line_width(0.4)
            pdf.line(15, pdf.get_y(), 195, pdf.get_y())
            pdf.ln(2)
            continue

        if line.startswith('### '):
            if pdf.get_y() > 255:
                pdf.add_page()
            h3_text = clean_markdown_text(line[4:])
            pdf.ln(2)
            pdf.set_font("UIFont", "B", 10.5)
            pdf.set_text_color(35, 60, 90)
            pdf.multi_cell(180, 5.5, h3_text)
            pdf.ln(1)
            continue

        if line.startswith('#### '):
            if pdf.get_y() > 260:
                pdf.add_page()
            h4_text = clean_markdown_text(line[5:])
            pdf.ln(1.5)
            pdf.set_font("UIFont", "B", 9.5)
            pdf.set_text_color(60, 80, 105)
            pdf.multi_cell(180, 5, h4_text)
            pdf.ln(0.5)
            continue

        # Blockquote / Quotes
        if line.startswith('> '):
            if pdf.get_y() > 260:
                pdf.add_page()
            quote_text = clean_markdown_text(line[2:])
            pdf.set_font("UIFont", "I", 9)
            pdf.set_text_color(50, 60, 70)
            pdf.set_fill_color(245, 248, 252)
            pdf.set_draw_color(70, 130, 180)
            pdf.set_line_width(0.8)
            y_before = pdf.get_y()
            pdf.multi_cell(176, 5, f"  {quote_text}", fill=True)
            y_after = pdf.get_y()
            pdf.line(15, y_before, 15, y_after)
            pdf.ln(1.5)
            continue

        # Bullet List Items
        if line.startswith('- ') or line.startswith('* '):
            if pdf.get_y() > 265:
                pdf.add_page()
            item_text = clean_markdown_text(line[2:])
            pdf.set_font("UIFont", "", 9)
            pdf.set_text_color(40, 45, 50)
            pdf.cell(5, 5, "•", ln=0)
            pdf.multi_cell(175, 4.8, item_text)
            pdf.ln(0.5)
            continue

        # Numbered List Items (1. , 2. )
        num_match = re.match(r'^(\d+)\.\s+(.*)', line)
        if num_match:
            if pdf.get_y() > 265:
                pdf.add_page()
            num_idx = num_match.group(1)
            item_text = clean_markdown_text(num_match.group(2))
            pdf.set_font("UIFont", "B", 9)
            pdf.set_text_color(30, 60, 100)
            pdf.cell(7, 5, f"{num_idx}.", ln=0)
            pdf.set_font("UIFont", "", 9)
            pdf.set_text_color(40, 45, 50)
            pdf.multi_cell(173, 4.8, item_text)
            pdf.ln(0.5)
            continue

        # Regular Paragraph
        if pdf.get_y() > 265:
            pdf.add_page()
        para_text = clean_markdown_text(line)
        pdf.set_font("UIFont", "", 9)
        pdf.set_text_color(40, 45, 50)
        pdf.multi_cell(180, 4.8, para_text)
        pdf.ln(1)

    if in_table:
        flush_table()

    # Output file
    os.makedirs(os.path.dirname(output_pdf_path), exist_ok=True)
    pdf.output(output_pdf_path)
    print(f"[SUCCESS] Successfully compiled PDF ({pdf.page_no()} pages): {output_pdf_path}")

if __name__ == '__main__':
    md_path = os.path.join("docs", "INTERVIEW_PREPARATION_GUIDE.md")
    pdf_path = os.path.join("docs", "CORTEXIUM_Interview_Preparation_Guide.pdf")
    build_pdf(md_path, pdf_path)
