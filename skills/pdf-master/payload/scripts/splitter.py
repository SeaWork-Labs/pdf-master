#!/usr/bin/env python3
"""
PDF拆分模块
"""

import argparse
import os
import sys
from pypdf import PdfReader, PdfWriter


def split_pdf(input_path: str, output_dir: str):
    """按页拆分PDF"""
    reader = PdfReader(input_path)
    total_pages = len(reader.pages)
    
    print(f"✂️ 拆分 {total_pages} 页...")
    
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        output_path = os.path.join(output_dir, f"page_{i+1}.pdf")
        with open(output_path, "wb") as f:
            writer.write(f)
        print(f"   ✅ 已生成: page_{i+1}.pdf")
    
    print(f"   ✅ 拆分完成，共 {total_pages} 个文件")


def main():
    parser = argparse.ArgumentParser(description="PDF拆分")
    parser.add_argument("--input", required=True, help="PDF文件路径")
    parser.add_argument("--output", default="./output/", help="输出目录")
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    split_pdf(args.input, args.output)


if __name__ == "__main__":
    main()