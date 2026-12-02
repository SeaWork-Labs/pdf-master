#!/usr/bin/env python3
"""
PDF合并模块
"""

import argparse
import os
import sys
from pypdf import PdfWriter, PdfReader


def merge_pdfs(input_paths: list, output_path: str):
    """合并多个PDF"""
    writer = PdfWriter()
    
    for pdf_path in input_paths:
        if not os.path.exists(pdf_path):
            print(f"   ⚠️ 文件不存在: {pdf_path}")
            continue
        try:
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                writer.add_page(page)
            print(f"   ✅ 已添加: {pdf_path} ({len(reader.pages)}页)")
        except Exception as e:
            print(f"   ❌ 无法读取: {pdf_path} - {e}")
    
    if len(writer.pages) > 0:
        with open(output_path, "wb") as f:
            writer.write(f)
        print(f"   📁 合并完成: {output_path} ({len(writer.pages)}页)")
    else:
        print("   ❌ 没有可合并的页面")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="PDF合并")
    parser.add_argument("--inputs", nargs="+", required=True, help="多个PDF文件路径")
    parser.add_argument("--output", default="./output/", help="输出目录")
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    
    output_path = os.path.join(args.output, "merged.pdf")
    merge_pdfs(args.inputs, output_path)


if __name__ == "__main__":
    main()