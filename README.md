# HDFS 小文件分析（fsimage 元数据画像）

针对 HDFS 小文件问题的分析工具与结论报告：从 NameNode 元数据出发，量化"小文件到底有多少、
集中在哪些目录、被谁写入、占了多少副本空间"，为合并策略（HAR / 归档 / 改写）提供数据依据。

## 功能概览

- **元数据拉取**：通过 NNA（NameNode Analytics）API 分页拉取集群元数据，落盘为 CSV
- **多维统计**：文件大小分布、副本数分布、目录空间排行、用户/组分布
- **报告输出**：生成 Markdown 集群画像报告 + 明细 CSV，可直接用于汇报
- **技术文档**：附带项目深度解析与技栈说明页面（HTML）

## 产出物

```
nna_report/
  nna_cluster_report.md          # 集群画像总报告
  file_size_distribution.csv     # 文件大小分布
  file_replica_distribution.csv  # 副本数分布
  top_dirs_by_diskspace.csv      # 目录空间占用 TOP
  user_distribution.csv          # 用户维度分布
  group_distribution.csv         # 用户组维度分布
```

## 使用方式

```bash
python3 nna_analyzer.py --host <namenode-host> --port 8080
```

脚本默认输出到 `/tmp/nna_report`，可通过参数调整输出目录。依赖：`requests`。

## 文档

- `nna_tech_stack.html` —— 技术栈与实现思路说明
- `nna_project_deep_dive.html` —— 项目深度解析（架构、指标定义、分析结论）

## 说明

- 原始 `fsimage.csv`（约 1.5GB）为集群真实元数据导出，**未纳入仓库**；
  需要复现请用自己的 fsimage 导出，或在 NNA 侧重新拉取。
- 仓库内的 `nna_report/` 为聚合统计结果（仅目录级 TOP 与用户/组计数），不含单个文件路径明细。
- 报告中的**用户名与组名已做哈希替换**（`u_` + 8 位摘要），同一名称在全仓库中映射一致，
  统计口径与占比不受影响，但无法反查真实账号。
