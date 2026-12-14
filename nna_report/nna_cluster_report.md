# HDFS 集群元数据分析报告

**生成时间**: 2026-08-03 16:54:15
**NNA 地址**: http://10.0.3.32:8080

---

## 1. 总体概况

```
Current active connections: 1
Current running queries:
/info:default_unsecured_user

Current system time (ms): 1785747254109
Ready to service queries: true
Guarding against queries: false
Ready to service history: false
Ready to service suggestions: false

Current suggestion analysis state: sleep
Current suggestion analysis percentage: 0.0%

Current TxID: 5712139880
Analysis TxID: 0
Analysis TxID delta: 0
INode GSet size: 11132793

INodeFile set size: 9857649
INodeFile set percentage: 88.54606

INodeDir set size: 1275144
INodeDir set percentage: 11.453945

Cached directories for analysis::
Cached directories size: 0

Cached queries for analysis::
Cached queries size: 0

```

## 2. 文件大小分布

| 大小范围 | 文件数量 |
|----------|----------|
| 1 KB | 675,961 |
| 0 B | 1,165,813 |
| 1 MB | 3,806,146 |
| 1 GB+ | 2,875 |
| 256 MB | 236,631 |
| 512 MB | 77,202 |
| 128 MB | 523,389 |
| 64 MB | 2,305,022 |
| 16 MB | 1,061,464 |
| 1 GB | 3,146 |

## 3. 副本数分布

| 副本数 | 文件数量 |
|--------|----------|
| 2 | 28 |
| 3 | 9,468,874 |
| 4 | 294 |
| 16 | 1 |
| RS-6-3-1024k | 388,434 |
| 10 | 18 |

## 4. 用户文件数分布 Top 20

| 用户 | 文件数 |
|------|--------|
| u_7b5ad146 | 9,672,063 |
| u_5f1a557f | 182,701 |
| u_9ff8a032 | 2,722 |
| u_295c9180 | 68 |
| u_ef0be17b | 41 |
| u_ab67f403 | 22 |
| u_e7ddfb4b | 18 |
| u_643cca0c | 12 |
| u_92325a13 | 2 |

## 5. 用户组分布 Top 20

| 组 | 文件数 |
|----|--------|
| u_7b5ad146 | 6,958,739 |
| u_4943090f | 2,898,910 |

## 6. 文件类型分布

*数据拉取失败*

## 7. 占用空间最大的目录 Top 20

| 目录 | 占用空间 |
|------|----------|
| /DC | 553.64 TB |
| /DCBK | 25.41 TB |
| /user | 24.93 TB |
| /tmp | 4.35 TB |
| /recommend | 1.08 TB |
| /crm | 357.42 GB |
| /LOG | 184.30 GB |
| /spark | 87.27 GB |
| /bi | 80.39 GB |
| /LOG_RESULT | 6.96 GB |
| /sobot | 5.91 GB |
| /download_task | 112.88 MB |
| /system | 679.31 KB |
| /hbase | 281.50 KB |
| /dwd | 12.17 KB |

## 8. 大文件统计（>128MB）

**大文件数量**: 319,854 个

## 9. 超过1年未访问的文件

**1年未访问文件数**: 2,869,257 个

> 建议：这些文件可能可以归档到冷存储或删除，释放集群空间

## 10. 0字节空文件

**0字节文件数**: 1,165,813 个

> 建议：检查这些文件是否为无效文件，可以考虑清理

## 11. 优化建议

- **高副本文件** (4副本, 294 个)：浪费存储空间，建议降低副本数
- **大量空文件** (1165813 个)：建议清理无用的0字节文件
- **大量大文件** (319854 个 >128MB)：考虑使用更大的 block size 或归档策略
- **大量陈旧文件** (2869257 个 >1年未访问)：建议实施数据生命周期管理，归档到冷存储

---
*报告由 NNA Analyzer 自动生成*