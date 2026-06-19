import os
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

# 报告文件路径
INPUT_MD = "project_report.md"
OUTPUT_DOCX = "智能语音处理实践考查报告.docx"

def set_style(run, size=12, bold=False, italic=False, font_name_en='Times New Roman', font_name_cn='宋体', color=None):
    """设置中西文混合字体和字号"""
    run.font.name = font_name_en
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name_cn)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color

def set_paragraph(paragraph, line_spacing=23, first_line_indent=24, space_after=0):
    """设置段落行距"""
    paragraph.paragraph_format.line_spacing = Pt(line_spacing)
    paragraph.paragraph_format.first_line_indent = Pt(first_line_indent)
    paragraph.paragraph_format.space_after = Pt(space_after)

def add_heading(doc, text, level=1):
    """添加标题，不缩进"""
    # Map MD levels to doc levels. MD starts with ## (level 2) as H1
    doc_level = 1
    if level == 2: doc_level = 1
    if level == 3: doc_level = 2
    if level == 4: doc_level = 3
    
    p = doc.add_heading('', level=doc_level)
    run = p.add_run(text)
    
    # Style based on level
    if doc_level == 1:
        set_style(run, size=16, bold=True, font_name_cn='黑体') # Level 1 Heading often use HeiTi
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(12)
    else:
        set_style(run, size=14, bold=True, font_name_cn='黑体')
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)

    p.paragraph_format.line_spacing = Pt(28)
    p.paragraph_format.first_line_indent = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

def parse_inline_styles(paragraph, text):
    """解析简单的行内样式 **bold** """
    # Split by bold markers
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            content = part[2:-2]
            run = paragraph.add_run(content)
            set_style(run, bold=True)
        else:
            if part:
                run = paragraph.add_run(part)
                set_style(run)

def create_report():
    if not os.path.exists(INPUT_MD):
        print(f"Error: {INPUT_MD} not found!")
        return

    doc = Document()
    
    # ==========================
    # 1. 生成封面 (Cover Page)
    # ==========================
    for _ in range(5): doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("智能语音处理综合实践\n考查报告")
    set_style(run, size=22, bold=True, font_name_cn='黑体') # Cover uses HeiTi often
    
    for _ in range(8): doc.add_paragraph()
    
    table = doc.add_table(rows=5, cols=2)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info = [
        ("项目名称：", "端到端实时智能语音识别与翻译系统"),
        ("学生姓名：", "__________________"),
        ("学    号：", "__________________"),
        ("专业班级：", "__________________"),
        ("指导教师：", "__________________")
    ]
    
    for i, (k, v) in enumerate(info):
        row = table.rows[i]
        p = row.cells[0].paragraphs[0]
        r = p.add_run(k)
        set_style(r, size=14, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p = row.cells[1].paragraphs[0]
        r = p.add_run(v)
        set_style(r, size=14)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    doc.add_page_break()

    # ==========================
    # 2. 解析 Markdown 内容
    # ==========================
    with open(INPUT_MD, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_code_block = False
    started = False # Flag to skip initial metadata
    
    for line in lines:
        line_s = line.strip()
        
        # Check start condition (Skip metadata until we hit "Abstract" or separator)
        if not started:
            if "摘要" in line or "Abstract" in line or line.startswith("## "):
                started = True
            else:
                continue

        # === Code Block Handling ===
        if line_s.startswith("```"):
            in_code_block = not in_code_block
            continue
        
        if in_code_block:
            # Add code line with specific spacing
            p = doc.add_paragraph()
            run = p.add_run(line.rstrip()) # Preserve indent
            set_style(run, size=10.5, font_name_en='Consolas') # Code font
            p.paragraph_format.line_spacing = Pt(14) # Compacter for code
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.left_indent = Pt(20)
            continue
            
        # === Normal Markdown Parsing ===
        if not line_s:
            continue # Skip empty lines
            
        # Headers
        if line.startswith("## "):
            add_heading(doc, line_s[3:], level=2)
        elif line.startswith("### "):
            add_heading(doc, line_s[4:], level=3)
        elif line.startswith("#### "):
            add_heading(doc, line_s[5:], level=4)
        
        # Lists
        elif line_s.startswith("- ") or line_s.startswith("* "):
            p = doc.add_paragraph(style='List Bullet')
            parse_inline_styles(p, line_s[2:])
            set_paragraph(p, first_line_indent=0)
            
        elif line_s.startswith("---"):
            doc.add_page_break()
            
        # Images placeholders
        elif "[请在此处插入截图" in line_s:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(line_s)
            set_style(run, color=RGBColor(255, 0, 0), bold=True) # Red note
            set_paragraph(p, first_line_indent=0)
            
        # Normal Paragraph
        else:
            # Fix standard line
            p = doc.add_paragraph()
            parse_inline_styles(p, line_s)
            set_paragraph(p)

    doc.save(OUTPUT_DOCX)
    print(f"Successfully generated {OUTPUT_DOCX}")

if __name__ == "__main__":
    create_report()
