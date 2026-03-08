"""
将Markdown格式的实验报告转换为Word文档
"""

import re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.shared import OxmlElement, qn

def markdown_to_word(md_file, docx_file):
    """
    将Markdown文件转换为Word文档
    
    参数:
        md_file (str): Markdown文件路径
        docx_file (str): 输出Word文件路径
    """
    # 创建Word文档
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    font = style.font
    font.name = '宋体'
    font.size = Pt(12)
    
    # 读取Markdown文件
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 按行分割内容
    lines = content.split('\n')
    
    # 处理每一行
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 跳过空行
        if not line:
            i += 1
            continue
            
        # 处理标题
        if line.startswith('#'):
            level = 0
            while level < len(line) and line[level] == '#':
                level += 1
            title_text = line[level:].strip()
            
            # 标题文本
            if level == 1:
                p = doc.add_heading(title_text, level=1)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif level == 2:
                p = doc.add_heading(title_text, level=2)
            elif level == 3:
                p = doc.add_heading(title_text, level=3)
            else:
                p = doc.add_heading(title_text, level=4)
        
        # 处理粗体文本
        elif line.startswith('**') and line.endswith('**'):
            p = doc.add_paragraph()
            run = p.add_run(line[2:-2])
            run.bold = True
        
        # 处理代码块
        elif line.startswith('```'):
            # 确定代码块类型
            code_type = line[3:].strip() if len(line) > 3 else ''
            
            # 跳过代码块开始标记
            i += 1
            
            # 获取代码块内容
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            
            # 添加代码块到文档
            p = doc.add_paragraph()
            code_text = '\n'.join(code_lines)
            run = p.add_run(code_text)
            run.font.name = 'Consolas'
            run.font.size = Pt(10)
            
        # 处理列表项
        elif line.startswith('- ') or line.startswith('* '):
            p = doc.add_paragraph(line[2:], style='List Bullet')
        
        # 处理数字列表
        elif re.match(r'^\d+\.\s', line):
            p = doc.add_paragraph(re.sub(r'^\d+\.\s', '', line), style='List Number')
        
        # 处理普通段落
        else:
            p = doc.add_paragraph(line)
        
        i += 1
    
    # 保存Word文档
    doc.save(docx_file)
    print(f"转换完成，Word文档已保存为: {docx_file}")

if __name__ == "__main__":
    # 转换实验报告
    markdown_to_word("实验报告.md", "豆瓣电影Top250数据分析系统实验报告.docx")