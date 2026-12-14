#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NNA 集群元数据分析脚本
功能：通过 NNA API 拉取数据，生成 CSV 和分析报告
使用：python3 nna_analyzer.py --host 10.0.3.32 --port 8080
"""

import requests
import json
import csv
import os
import argparse
from datetime import datetime

# ============ 配置 ============

NNA_HOST = "10.0.3.32"
NNA_PORT = 8080
OUTPUT_DIR = "/tmp/nna_report"
BASE_URL = f"http://{NNA_HOST}:{NNA_PORT}"

# ============ API 调用 ============

def api_get(path, params=None):
    """调用 NNA API"""
    url = f"{BASE_URL}{path}"
    try:
        resp = requests.get(url, params=params, timeout=300)
        if resp.status_code != 200:
            body = resp.text[:300] if resp.text else ""
            print(f"[ERROR] {url}: HTTP {resp.status_code}")
            if body:
                print(f"  Response: {body}")
            return None
        return resp.text
    except Exception as e:
        print(f"[ERROR] {url}: {e}")
        return None

def parse_histogram_csv(text):
    """解析直方图 CSV 数据（无表头，格式: bucket,count）"""
    if not text:
        return []
    lines = text.strip().split('\n')
    result = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split(',')
        if len(parts) >= 2:
            try:
                result.append({"bucket": parts[0].strip(), "count": int(parts[1].strip())})
            except (ValueError, IndexError):
                pass
    return result

# ============ 数据拉取 ============

def get_content_summary():
    """获取集群基本信息（通过 /info 端点）"""
    print("[1/10] 获取集群信息...")
    text = api_get("/info")
    return text

def get_file_size_histogram():
    """获取文件大小分布"""
    print("[2/10] 获取文件大小分布...")
    text = api_get("/histogram", {"set": "files", "type": "fileSize", "histogramOutput": "csv"})
    return parse_histogram_csv(text)

def get_file_replica_histogram():
    """获取副本数分布"""
    print("[3/10] 获取副本数分布...")
    text = api_get("/histogram", {"set": "files", "type": "fileReplica", "histogramOutput": "csv"})
    return parse_histogram_csv(text)

def get_user_histogram():
    """获取用户分布"""
    print("[4/10] 获取用户分布...")
    text = api_get("/histogram", {"set": "files", "type": "user", "histogramOutput": "csv"})
    return parse_histogram_csv(text)

def get_group_histogram():
    """获取组分布"""
    print("[5/10] 获取组分布...")
    text = api_get("/histogram", {"set": "files", "type": "group", "histogramOutput": "csv"})
    return parse_histogram_csv(text)

def get_file_type_histogram():
    """获取文件类型分布（通过 histogram 直接查询，绕过缓存）"""
    print("[6/10] 获取文件类型分布...")
    text = api_get("/histogram", {
        "set": "files",
        "type": "fileType",
        "histogramOutput": "csv",
        "sum": "count"
    })
    return text

def get_top_dirs_by_size():
    """获取占用空间最大的一级目录"""
    print("[7/10] 获取大目录 Top 20...")
    # parentDirDepth=1 表示按一级目录分组（如 /user, /tmp, /data）
    # parentDirDepth=0 只返回 "/"，无意义
    text = api_get("/histogram", {
        "set": "files",
        "type": "parentDir",
        "histogramOutput": "csv",
        "sum": "diskspaceConsumed",
        "parentDirDepth": "1",
        "top": "20",
        "sortDescending": "true"
    })
    return parse_histogram_csv(text)

def get_large_files():
    """获取大文件（>128MB）"""
    print("[8/10] 获取大文件（>128MB）...")
    text = api_get("/filter", {
        "set": "files",
        "filters": "fileSize:gt:134217728",
        "sum": "count"
    })
    return text

def get_old_files():
    """获取超过1年未访问的文件"""
    print("[9/10] 获取超过1年未访问的文件...")
    text = api_get("/filter", {
        "set": "files",
        "filters": "accessTime:olderThanYears:1",
        "sum": "count"
    })
    return text

def get_zero_byte_files():
    """获取0字节文件"""
    print("[10/10] 获取0字节文件...")
    text = api_get("/filter", {
        "set": "files",
        "filters": "fileSize:eq:0",
        "sum": "count"
    })
    return text

# ============ CSV 输出 ============

def save_csv(filename, data, headers):
    """保存 CSV 文件"""
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in data:
            writer.writerow(row)
    print(f"  -> 已保存: {filepath}")
    return filepath

# ============ 报告生成 ============

def format_size(bytes_val):
    """格式化字节数"""
    try:
        b = float(bytes_val)
    except (ValueError, TypeError):
        return str(bytes_val)
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if abs(b) < 1024.0:
            return f"{b:.2f} {unit}"
        b /= 1024.0
    return f"{b:.2f} EB"

def generate_report(info_json, file_size_hist, file_replica_hist,
                    user_hist, group_hist, file_types, top_dirs,
                    large_files, old_files, zero_files):
    """生成 Markdown 分析报告"""
    report = []
    report.append("# HDFS 集群元数据分析报告")
    report.append(f"\n**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"**NNA 地址**: {BASE_URL}")
    report.append("\n---\n")

    # 1. 总体概况
    report.append("## 1. 总体概况\n")
    if info_json:
        report.append("```")
        report.append(info_json)
        report.append("```\n")
    else:
        report.append("*数据拉取失败*\n")

    # 2. 文件大小分布
    report.append("## 2. 文件大小分布\n")
    report.append("| 大小范围 | 文件数量 |")
    report.append("|----------|----------|")
    for item in file_size_hist:
        report.append(f"| {item['bucket']} | {item['count']:,} |")
    report.append("")

    # 3. 副本数分布
    report.append("## 3. 副本数分布\n")
    report.append("| 副本数 | 文件数量 |")
    report.append("|--------|----------|")
    for item in file_replica_hist:
        report.append(f"| {item['bucket']} | {item['count']:,} |")
    report.append("")

    # 4. 用户分布 Top 20
    report.append("## 4. 用户文件数分布 Top 20\n")
    sorted_users = sorted(user_hist, key=lambda x: x['count'], reverse=True)[:20]
    report.append("| 用户 | 文件数 |")
    report.append("|------|--------|")
    for item in sorted_users:
        report.append(f"| {item['bucket']} | {item['count']:,} |")
    report.append("")

    # 5. 组分布 Top 20
    report.append("## 5. 用户组分布 Top 20\n")
    sorted_groups = sorted(group_hist, key=lambda x: x['count'], reverse=True)[:20]
    report.append("| 组 | 文件数 |")
    report.append("|----|--------|")
    for item in sorted_groups:
        report.append(f"| {item['bucket']} | {item['count']:,} |")
    report.append("")

    # 6. 文件类型分布
    report.append("## 6. 文件类型分布\n")
    if file_types:
        # 解析 CSV 格式: fileType,count
        file_type_items = parse_histogram_csv(file_types)
        if file_type_items:
            sorted_ft = sorted(file_type_items, key=lambda x: x['count'], reverse=True)[:20]
            report.append("| 文件类型 | 文件数 |")
            report.append("|----------|--------|")
            for item in sorted_ft:
                report.append(f"| {item['bucket']} | {item['count']:,} |")
            report.append("")
        else:
            report.append("```\n" + file_types + "\n```\n")
    else:
        report.append("*数据拉取失败*\n")

    # 7. 大目录 Top 20
    report.append("## 7. 占用空间最大的目录 Top 20\n")
    if top_dirs:
        sorted_dirs = sorted(top_dirs, key=lambda x: x['count'], reverse=True)[:20]
        report.append("| 目录 | 占用空间 |")
        report.append("|------|----------|")
        for item in sorted_dirs:
            report.append(f"| {item['bucket']} | {format_size(item['count'])} |")
        report.append("")
    else:
        report.append("*数据拉取失败（parentDir 直方图无数据）*\n")

    # 8. 大文件统计
    report.append("## 8. 大文件统计（>128MB）\n")
    if large_files:
        try:
            large_count = int(large_files.strip())
            report.append(f"**大文件数量**: {large_count:,} 个")
        except:
            report.append(f"**大文件数量**: {large_files}")
    else:
        report.append("*数据拉取失败*")
    report.append("")

    # 9. 陈旧文件统计
    report.append("## 9. 超过1年未访问的文件\n")
    if old_files:
        try:
            old_count = int(old_files.strip())
            report.append(f"**1年未访问文件数**: {old_count:,} 个")
            if old_count > 0:
                report.append("\n> 建议：这些文件可能可以归档到冷存储或删除，释放集群空间")
        except:
            report.append(f"**1年未访问文件数**: {old_files}")
    else:
        report.append("*数据拉取失败*")
    report.append("")

    # 10. 0字节文件统计
    report.append("## 10. 0字节空文件\n")
    if zero_files:
        try:
            zero_count = int(zero_files.strip())
            report.append(f"**0字节文件数**: {zero_count:,} 个")
            if zero_count > 0:
                report.append("\n> 建议：检查这些文件是否为无效文件，可以考虑清理")
        except:
            report.append(f"**0字节文件数**: {zero_files}")
    else:
        report.append("*数据拉取失败*")
    report.append("")

    # 11. 优化建议
    report.append("## 11. 优化建议\n")

    # 基于数据生成建议
    suggestions = []

    # 副本数建议
    for item in file_replica_hist:
        if item['bucket'] == '1' and item['count'] > 1000:
            suggestions.append(f"- **单副本文件过多** ({item['count']:,} 个)：存在数据丢失风险，建议增加副本数")
        if item['bucket'] in ['4', '5', '6'] and item['count'] > 100:
            suggestions.append(f"- **高副本文件** ({item['bucket']}副本, {item['count']:,} 个)：浪费存储空间，建议降低副本数")

    # 0字节文件建议
    if zero_files:
        try:
            if int(zero_files.strip()) > 1000:
                suggestions.append(f"- **大量空文件** ({zero_files.strip()} 个)：建议清理无用的0字节文件")
        except:
            pass

    # 大文件建议
    if large_files:
        try:
            if int(large_files.strip()) > 10000:
                suggestions.append(f"- **大量大文件** ({large_files.strip()} 个 >128MB)：考虑使用更大的 block size 或归档策略")
        except:
            pass

    # 陈旧文件建议
    if old_files:
        try:
            if int(old_files.strip()) > 10000:
                suggestions.append(f"- **大量陈旧文件** ({old_files.strip()} 个 >1年未访问)：建议实施数据生命周期管理，归档到冷存储")
        except:
            pass

    if suggestions:
        report.extend(suggestions)
    else:
        report.append("*根据数据分析，暂无明显优化建议*")

    report.append("")
    report.append("---")
    report.append("*报告由 NNA Analyzer 自动生成*")

    return '\n'.join(report)

# ============ 主函数 ============

def main():
    global NNA_HOST, NNA_PORT, BASE_URL

    parser = argparse.ArgumentParser(description='NNA 集群元数据分析')
    parser.add_argument('--host', default='10.0.3.32', help='NNA 主机地址')
    parser.add_argument('--port', default=8080, type=int, help='NNA 端口')
    parser.add_argument('--output', default='/tmp/nna_report', help='输出目录')
    args = parser.parse_args()

    NNA_HOST = args.host
    NNA_PORT = args.port
    BASE_URL = f"http://{NNA_HOST}:{NNA_PORT}"
    OUTPUT_DIR = args.output

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"=" * 60)
    print(f"  NNA 集群元数据分析")
    print(f"  目标: {BASE_URL}")
    print(f"  输出: {OUTPUT_DIR}")
    print(f"=" * 60)
    print()

    # 拉取数据
    info_json = get_content_summary()
    file_size_hist = get_file_size_histogram()
    file_replica_hist = get_file_replica_histogram()
    user_hist = get_user_histogram()
    group_hist = get_group_histogram()
    file_types = get_file_type_histogram()
    top_dirs = get_top_dirs_by_size()
    large_files = get_large_files()
    old_files = get_old_files()
    zero_files = get_zero_byte_files()

    print()
    print("生成 CSV 文件...")

    # 保存 CSV
    save_csv("file_size_distribution.csv",
             [[item['bucket'], item['count']] for item in file_size_hist],
             ["大小范围", "文件数"])

    save_csv("file_replica_distribution.csv",
             [[item['bucket'], item['count']] for item in file_replica_hist],
             ["副本数", "文件数"])

    save_csv("user_distribution.csv",
             [[item['bucket'], item['count']] for item in sorted(user_hist, key=lambda x: x['count'], reverse=True)],
             ["用户", "文件数"])

    save_csv("group_distribution.csv",
             [[item['bucket'], item['count']] for item in sorted(group_hist, key=lambda x: x['count'], reverse=True)],
             ["组", "文件数"])

    save_csv("top_dirs_by_diskspace.csv",
             [[item['bucket'], item['count']] for item in sorted(top_dirs, key=lambda x: x['count'], reverse=True)[:20]],
             ["目录", "占用空间(bytes)"])

    # 生成报告
    print("生成分析报告...")
    report = generate_report(info_json, file_size_hist, file_replica_hist,
                            user_hist, group_hist, file_types, top_dirs,
                            large_files, old_files, zero_files)

    report_file = os.path.join(OUTPUT_DIR, "nna_cluster_report.md")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"  -> 报告已保存: {report_file}")

    print()
    print(f"=" * 60)
    print(f"  分析完成！")
    print(f"  报告: {report_file}")
    print(f"  CSV 文件: {OUTPUT_DIR}/")
    print(f"=" * 60)

if __name__ == "__main__":
    main()
