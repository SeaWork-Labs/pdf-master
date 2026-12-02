#!/usr/bin/env python3
"""
PDF全能处理大师 - 统一入口
自动识别任务类型并执行对应操作
"""

import argparse
import os
import sys
import subprocess
import json
import yaml
from pathlib import Path
import re


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "config.yaml")
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return {}


def detect_task(user_input: str, file_path: str):
    """
    根据用户输入自动检测任务类型
    支持自然语言触发
    """
    input_lower = user_input.lower()
    
    if any(kw in input_lower for kw in ["表格", "excel", "table", "提取表格"]):
        return "extract-tables"
    if any(kw in input_lower for kw in ["合并", "merge", "合并pdf"]):
        return "merge"
    if any(kw in input_lower for kw in ["拆分", "split", "按页"]):
        return "split"
    if any(kw in input_lower for kw in ["水印", "watermark", "加密", "encrypt", "密码"]):
        return "watermark-encrypt"
    if any(kw in input_lower for kw in ["ocr", "扫描", "图片"]):
        return "ocr"
    if any(kw in input_lower for kw in ["表单", "填写", "form", "fill"]):
        return "fill-form"
    # 默认：提取文本
    return "extract-text"


def extract_text(pdf_path: str, output_dir: str, config: dict):
    """提取PDF文本"""
    print("📄 提取PDF文本...")
    cmd = [
        sys.executable,
        "scripts/text_extractor.py",
        "--input", pdf_path,
        "--output", output_dir,
        "--ocr" if config.get("ocr", {}).get("enabled", False) else ""
    ]
    cmd = [c for c in cmd if c]  # 移除空参数
    subprocess.run(cmd, check=True)
    print("   ✅ 文本提取完成")


def extract_tables(pdf_path: str, output_dir: str, config: dict):
    """提取PDF表格→Excel"""
    print("📊 提取PDF表格...")
    cmd = [
        sys.executable,
        "scripts/table_extractor.py",
        "--input", pdf_path,
        "--output", output_dir,
        "--strategy", config.get("table", {}).get("strategy", "lattice")
    ]
    subprocess.run(cmd, check=True)
    print("   ✅ 表格已导出为Excel")


def merge_pdfs(pdf_paths: list, output_dir: str):
    """合并多个PDF"""
    print("📚 合并PDF文件...")
    cmd = [
        sys.executable,
        "scripts/merger.py",
        "--inputs"] + pdf_paths + [
        "--output", output_dir
    ]
    subprocess.run(cmd, check=True)
    print("   ✅ 合并完成")


def split_pdf(pdf_path: str, output_dir: str):
    """拆分PDF"""
    print("✂️ 拆分PDF文件...")
    cmd = [
        sys.executable,
        "scripts/splitter.py",
        "--input", pdf_path,
        "--output", output_dir
    ]
    subprocess.run(cmd, check=True)
    print("   ✅ 拆分完成")


def add_watermark_encrypt(pdf_path: str, output_dir: str, config: dict):
    """添加水印和加密"""
    print("🔐 添加水印和加密...")
    cmd = [
        sys.executable,
        "scripts/watermaker.py",
        "--input", pdf_path,
        "--output", output_dir,
        "--watermark", "CONFIDENTIAL",
        "--encrypt"
    ]
    subprocess.run(cmd, check=True)
    print("   ✅ 水印和加密完成")


def main():
    parser = argparse.ArgumentParser(description="PDF全能处理大师")
    parser.add_argument("--input", help="PDF文件路径")
    parser.add_argument("--inputs", nargs="+", help="多个PDF文件路径（合并用）")
    parser.add_argument("--task", help="任务类型: extract-text, extract-tables, merge, split, watermark-encrypt, ocr, fill-form")
    parser.add_argument("--output", default="./output/", help="输出目录")
    parser.add_argument("--user-input", help="用户原始输入（用于自动检测任务）")
    parser.add_argument("--skip-confirm", action="store_true", help="跳过确认")
    args = parser.parse_args()

    config = load_config()
    os.makedirs(args.output, exist_ok=True)
    
    # 自动检测任务
    task = args.task
    if not task and args.user_input and args.input:
        task = detect_task(args.user_input, args.input)
    elif not task:
        print("❌ 请指定任务类型或提供用户输入")
        sys.exit(1)
    
    print("=" * 60)
    print("📄 PDF全能处理大师")
    print("=" * 60)
    
    try:
        if task == "extract-text":
            extract_text(args.input, args.output, config)
        elif task == "extract-tables":
            extract_tables(args.input, args.output, config)
        elif task == "merge":
            if not args.inputs:
                print("❌ 合并需要提供多个PDF文件路径（--inputs）")
                sys.exit(1)
            merge_pdfs(args.inputs, args.output)
        elif task == "split":
            split_pdf(args.input, args.output)
        elif task in ["watermark-encrypt", "watermark", "encrypt"]:
            add_watermark_encrypt(args.input, args.output, config)
        elif task == "ocr":
            extract_text(args.input, args.output, config)  # OCR已集成
        else:
            print(f"❌ 未知任务类型: {task}")
            sys.exit(1)
        
        print("\n" + "=" * 60)
        print("🎉 处理完成！")
        print(f"📁 输出目录: {args.output}")
        print("=" * 60)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 执行失败: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断")
        sys.exit(0)


if __name__ == "__main__":
    main()