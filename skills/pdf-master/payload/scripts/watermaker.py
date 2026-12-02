#!/usr/bin/env python3
"""
PDF水印+加密模块
"""

import argparse
import os
import sys
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
import tempfile


def create_watermark_pdf(text: str, output_path: str):
    """创建水印PDF"""
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # 对角线水印
    c.setFont("Helvetica", 40)
    c.setFillColorRGB(0.5, 0.5, 0.5, alpha=0.3)
    c.saveState()
    c.translate(width/2, height/2)
    c.rotate(45)
    c.drawCentredString(0, 0, text)
    c.restoreState()
    c.save()


def add_watermark(input_path: str, output_path: str, watermark_text: str):
    """给PDF添加水印"""
    # 创建水印PDF
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        watermark_path = tmp.name
        create_watermark_pdf(watermark_text, watermark_path)
    
    # 应用水印
    watermark = PdfReader(watermark_path).pages[0]
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    for page in reader.pages:
        page.merge_page(watermark)
        writer.add_page(page)
    
    with open(output_path, "wb") as f:
        writer.write(f)
    
    os.unlink(watermark_path)
    print(f"   ✅ 水印已添加: {watermark_text}")


def encrypt_pdf(input_path: str, output_path: str, password: str):
    """加密PDF"""
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    for page in reader.pages:
        writer.add_page(page)
    
    writer.encrypt(password)
    
    with open(output_path, "wb") as f:
        writer.write(f)
    print(f"   ✅ PDF已加密")


def main():
    parser = argparse.ArgumentParser(description="PDF水印+加密")
    parser.add_argument("--input", required=True, help="PDF文件路径")
    parser.add_argument("--output", default="./output/", help="输出目录")
    parser.add_argument("--watermark", default="CONFIDENTIAL", help="水印文字")
    parser.add_argument("--encrypt", action="store_true", help="启用加密")
    parser.add_argument("--password", default="password123", help="加密密码")
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    
    basename = os.path.splitext(os.path.basename(args.input))[0]
    output_path = os.path.join(args.output, f"{basename}_processed.pdf")
    
    print(f"🔐 处理PDF: {args.input}")
    
    # 先加水印
    add_watermark(args.input, output_path, args.watermark)
    
    # 再加密
    if args.encrypt:
        encrypted_path = os.path.join(args.output, f"{basename}_encrypted.pdf")
        encrypt_pdf(output_path, encrypted_path, args.password)
        os.remove(output_path)
        output_path = encrypted_path
    
    print(f"   📁 输出: {output_path}")


if __name__ == "__main__":
    main()