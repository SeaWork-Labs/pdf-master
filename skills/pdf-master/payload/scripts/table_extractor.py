#!/usr/bin/env python3
"""
PDF表格提取模块
自动识别并提取PDF中的表格，导出为Excel
"""

import argparse
import os
import sys
import pandas as pd
import pdfplumber


def extract_tables(pdf_path: str, strategy: str = "lattice") -> list:
    """
    提取PDF中的所有表格
    strategy: lattice(基于线条) / stream(基于空白) [citation:3][citation:6]
    """
    tables_data = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            # 自动检测表格
            tables = page.extract_tables({
                "vertical_strategy": strategy,
                "horizontal_strategy": strategy
            })
            
            for table in tables:
                if table and len(table) > 1:
                    # 尝试使用第一行作为列名
                    try:
                        df = pd.DataFrame(table[1:], columns=table[0])
                    except:
                        df = pd.DataFrame(table)
                    tables_data.append({
                        "page": page_num + 1,
                        "dataframe": df
                    })
    
    return tables_data


def main():
    parser = argparse.ArgumentParser(description="PDF表格提取")
    parser.add_argument("--input", required=True, help="PDF文件路径")
    parser.add_argument("--output", default="./output/", help="输出目录")
    parser.add_argument("--strategy", default="lattice", choices=["lattice", "stream"])
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    
    print(f"📊 开始提取表格: {args.input}")
    
    tables = extract_tables(args.input, args.strategy)
    
    if not tables:
        print("   ⚠️ 未检测到表格")
        # 尝试使用另一种策略重试 [citation:3]
        print("   🔄 尝试使用备用策略...")
        tables = extract_tables(args.input, "stream" if args.strategy == "lattice" else "lattice")
    
    if tables:
        # 导出到Excel
        output_path = os.path.join(args.output, "extracted_tables.xlsx")
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            for i, table_info in enumerate(tables):
                sheet_name = f"Page{table_info['page']}_{i+1}"[:31]  # Excel限制31字符
                table_info['dataframe'].to_excel(writer, sheet_name=sheet_name, index=False)
        
        print(f"   ✅ 提取了 {len(tables)} 个表格")
        print(f"   📁 输出: {output_path}")
    else:
        print("   ❌ 未能提取到任何表格")
        sys.exit(1)


if __name__ == "__main__":
    main()