
# -*- coding: utf-8 -*-
"""
查找指定目录中在整个电脑其他位置有同名文件的文件
使用 Everything (es.exe) 进行搜索

用法:
    python find_duplicates.py <目标目录> [--delete] [--dry-run]
"""

import subprocess
import os
import sys
import argparse
from pathlib import Path

ES_PATH = r"D:\apps\Everything-1.4.1.1029.x86\es.exe"


def safe_print(text):
    """安全地打印包含中文和特殊字符的文本"""
    try:
        print(text)
    except UnicodeEncodeError:
        sys.stdout.buffer.write((text + '\n').encode('utf-8', errors='replace'))


def es_search(query):
    """使用 es.exe 搜索文件"""
    try:
        cmd = f'"{ES_PATH}" "{query}"'
        result = subprocess.run(
            cmd,
            capture_output=True,
            shell=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        try:
            output = result.stdout.decode('gbk', errors='replace')
        except:
            output = result.stdout.decode('utf-8', errors='replace')
        
        lines = output.strip().split('\n') if output.strip() else []
        return [l.strip() for l in lines if l.strip()]
    except Exception as e:
        print(f"Error: {e}")
        return []


def get_files_in_dir(directory):
    """获取目录下所有文件（递归）"""
    files = []
    for root, _, filenames in os.walk(directory):
        for f in filenames:
            files.append(os.path.join(root, f))
    return files


def find_duplicates(target_dir, delete=False, dry_run=False):
    """查找并可选删除有备份的文件"""

    target_dir = str(Path(target_dir).resolve())
    target_dir_lower = os.path.normpath(target_dir).lower()
    if not target_dir_lower.endswith(os.sep):
        target_dir_lower += os.sep
    safe_print(f"Scanning: {target_dir}")

    # 直接用 os.walk 获取文件列表（更快）
    files = get_files_in_dir(target_dir)
    safe_print(f"Found {len(files)} files\n")

    duplicates = []

    for i, filepath in enumerate(files, 1):
        filename = os.path.basename(filepath)
        
        # 搜索同名的文件
        query = f'"{filename}"'
        matches = es_search(query)

        # 过滤：只保留其他位置的备份（排除当前文件和目标目录内的其他文件）
        filepath_lower = os.path.normpath(filepath).lower()
        other_copies = []
        for m in matches:
            m_lower = os.path.normpath(m).lower()
            if m_lower != filepath_lower and not m_lower.startswith(target_dir_lower):
                other_copies.append(m)

        if other_copies:
            duplicates.append({
                'file': filepath,
                'copies': other_copies
            })
            sys.stdout.buffer.write(f"[{i}/{len(files)}] DUP: {filename}\n".encode('utf-8', errors='replace'))
            sys.stdout.buffer.write(f"         Copy at: {other_copies[0]}\n".encode('utf-8', errors='replace'))

        if i % 200 == 0:
            safe_print(f"[{i}/{len(files)}] scanning...")

    safe_print(f"\n{'='*60}")
    safe_print(f"扫描完成！找到 {len(duplicates)} 个有备份的文件")

    if duplicates:
        total_size = 0
        for d in duplicates:
            try:
                total_size += os.path.getsize(d['file'])
            except (OSError, IOError):
                pass
        
        safe_print(f"可释放空间: {total_size / 1024 / 1024:.1f} MB")

        # 保存结果到文件
        result_file = "duplicates_result.txt"
        with open(result_file, 'w', encoding='utf-8') as f:
            for d in duplicates:
                f.write(f"{d['file']}\n")
        safe_print(f"结果已保存到: {result_file}")

        if delete or dry_run:
            safe_print(f"\n{'='*60}")
            if dry_run:
                safe_print("【模拟模式】以下文件将被删除:")
            else:
                safe_print("【执行删除】删除以下文件:")
            
            deleted_count = 0
            failed_count = 0
            for d in duplicates:
                if dry_run:
                    safe_print(f"  [模拟] {d['file']}")
                else:
                    try:
                        os.remove(d['file'])
                        safe_print(f"  [删除] {d['file']}")
                        deleted_count += 1
                    except Exception as e:
                        safe_print(f"  [失败] {d['file']} - {e}")
                        failed_count += 1
            
            if not dry_run:
                safe_print(f"\n删除完成: 成功 {deleted_count} 个, 失败 {failed_count} 个")

    return duplicates


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='查找在电脑其他位置有备份的文件')
    parser.add_argument('directory', nargs='?', default=r'D:\download\edge', 
                        help='要扫描的目录 (默认: D:\\download\\edge)')
    parser.add_argument('--delete', action='store_true', help='删除有备份的文件')
    parser.add_argument('--dry-run', action='store_true', help='模拟删除，显示将要删除的文件')

    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        safe_print(f"错误: 目录不存在 - {args.directory}")
        sys.exit(1)

    find_duplicates(args.directory, delete=args.delete, dry_run=args.dry_run)
