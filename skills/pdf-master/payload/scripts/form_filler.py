#!/usr/bin/env python3
"""
PDF表单填写模块
自动识别并填写PDF表单字段
"""

import argparse
import os
import sys
from pypdf import PdfReader, PdfWriter


def list_form_fields(input_path: str):
    """列出PDF中的所有表单字段"""
    reader = PdfReader(input_path)
    
    if not reader.get_fields():
        print("   ⚠️ 该PDF不包含表单字段")
        return {}
    
    fields = {}
    for field_name, field_value in reader.get_fields().items():
        fields[field_name] = {
            "type": field_value.get("/FT", "Unknown"),
            "value": field_value.get("/V", ""),
            "options": field_value.get("/Opt", [])
        }
        print(f"   📝 {field_name}: {fields[field_name]['type']}")
    
    return fields


def fill_form(input_path: str, output_path: str, fill_data: dict):
    """填写PDF表单"""
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    # 检查是否有表单字段
    fields = reader.get_fields()
    if not fields:
        print("   ⚠️ 该PDF不包含表单字段")
        return
    
    # 将数据写入表单
    for page in reader.pages:
        writer.add_page(page)
    
    # 更新表单数据
    writer.update_page_form_field_values(
        writer.pages[0],
        fill_data
    )
    
    with open(output_path, "wb") as f:
        writer.write(f)
    
    print(f"   ✅ 表单已填写: {output_path}")
    print(f"   📝 填写了 {len(fill_data)} 个字段")


def main():
    parser = argparse.ArgumentParser(description="PDF表单填写")
    parser.add_argument("--input", required=True, help="PDF文件路径")
    parser.add_argument("--output", default="./output/", help="输出目录")
    parser.add_argument("--list", action="store_true", help="仅列出表单字段")
    parser.add_argument("--data", help='填写数据JSON格式，如: {"name":"张三","email":"test@test.com"}')
    args = parser.parse_args()
    
    os.makedirs(args.output, exist_ok=True)
    
    print(f"📝 处理PDF表单: {args.input}")
    
    # 列出字段
    fields = list_form_fields(args.input)
    
    if args.list:
        return
    
    if args.data:
        import json
        try:
            fill_data = json.loads(args.data)
            basename = os.path.splitext(os.path.basename(args.input))[0]
            output_path = os.path.join(args.output, f"{basename}_filled.pdf")
            fill_form(args.input, output_path, fill_data)
        except json.JSONDecodeError:
            print("   ❌ 数据格式错误，请使用JSON格式")
            sys.exit(1)
    else:
        print("   ℹ️ 使用 --data 参数填写表单")
        print("   示例: --data '{\"name\":\"张三\",\"email\":\"test@test.com\"}'")


if __name__ == "__main__":
    main()