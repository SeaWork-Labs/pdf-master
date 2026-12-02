#!/usr/bin/env python3
"""
PDF文本提取模块
支持普通PDF和扫描件OCR
"""

import argparse
import os
import sys
import pdfplumber


def extract_text(pdf_path: str, use_ocr: bool = False) -> str:
    """提取PDF文本"""
    full_text = ""
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += f"\n--- Page {page.page_number} ---\n"
                full_text += text
    
    return full_text


def extract_with_ocr(pdf_path: str) -> str:
    """
    使用OCR处理扫描件
    需要安装: pytesseract, pdf2image [citation:1]
    """
    try:
        from pdf2image import convert_from_path
        import pytesseract
        
        images = convert_from_path(pdf_path, dpi=300)
        full_text = ""
        
        for i, image in enumerate(images):
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            full_text += f"\n--- Page {i+1} (OCR) ---\n"
            full_text += text
        
        return full_text
    except ImportError:
        print("⚠️ 请安装OCR依赖: pip install pytesseract pdf2image")
        print("   同时需要安装Tesseract OCR引擎")
        return ""


def main():
    parser = argparse.ArgumentParser(description="PDF文本提取")
    parser.add_argument("--input", required=True, help="PDF文件路径")
    parser.add_argument("--output", default="./output/", help="输出目录")
    parser.add_argument("--ocr", action="store_true", help="启用OCR（扫描件）")
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    
    print(f"📄 提取文本: {args.input}")
    
    if args.ocr:
        print("   🔍 使用OCR模式...")
        text = extract_with_ocr(args.input)
    else:
        text = extract_text(args.input)
    
    if text and len(text.strip()) > 10:
        output_path = os.path.join(args.output, "extracted_text.txt")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"   ✅ 提取了 {len(text)} 字符")
        print(f"   📁 输出: {output_path}")
    else:
        print("   ⚠️ 文本为空，可能是扫描件，建议启用OCR模式")
        sys.exit(1)


if __name__ == "__main__":
    main()