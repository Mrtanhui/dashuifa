# 公开图像采集

联系页为 [Mrtanhui/dashuifa](https://github.com/Mrtanhui/dashuifa)。common.py 在 User-Agent 中加入联系页。可用 DASHUIFA_REPO_URL 替换为维护者自己的 GitHub 地址。DASHUIFA_CONTACT_EMAIL 或本机 .local/collector-mail 可另附公开联系邮箱，后者不入库。

1. commons.py 解析获准分类与文件页，核查拍摄日期、权利标签、题注、版本和原件路径。仅访问白名单路径。新来源先人工阅读条款，拒绝、验证或异常时查阅 [停止记录](../docs/open_questions.md)。
2. approved.json 是已经逐项复核的文件清单。archive.py 将它与 sources.jsonl 的许可、修订号和 SHA-256 交叉验证。首次恢复缺失文件才会联网。限流与缓存由 common.py 统一处理。新文件或修订需要再次核权，不自动放行。
3. 其他机构网页、馆藏图录、论文只作人工阅读和自写摘要，未设置批量抓取器。受限制资料不留原件，不作为生成模型输入。
4. 录入新资料时用 scripts/sources_report.py 的 register 追加整行对象。每满十条更新报告并保留快照。重新核定权利时另写更正，勿改变历史时点的统计。
