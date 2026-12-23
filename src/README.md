# 编写与维护 · Editorial notes

[阅读目录 · Contents](../README.md)　·　[中文版](../zh-CN.md)　·　[English](../en.md)

## 选什么，怎样写

收录能追溯到后续应用、制度变动或公共讨论的事件。论文与模型需要交代后来谁使用了它、改变了什么。为说明技术的来路，时间线也收录统计决策、自动化设备等相邻领域的先例。分期是查阅线索，各地的发展节奏并不一致。

- **时间**　标题写的是哪件事，日期就对应哪件事。区分试验启动、结果公布和后续随访。日期只写到史料能支持的精度。同一年内仅知年份的事件排在该年开头，季节只用于大致排序。
- **实际影响**　优先引用原始论文、法律文本、档案和当事机构记录。写清样本、地区、比较对象和观察时间。平台统计、公司披露和工作论文要标明出处。一个地区的变化不能代表全球。
- **未来可能**　简述影响在什么条件下可能出现。后续有了证据，回到原条目更新实际影响。若新证据本身具有历史意义，另立条目。旧版可在 Git 历史中查阅。
- **来源**　链接数按不同网址计算，一篇论文的期刊页和公开摘要可能各占一个链接。部分出版物需要订阅。离线版保存正文与出处，访问外部原文需要联网。

## Selection and evidence

Include a milestone when it changed later research, daily practice, institutions or public debate. The timeline also includes precedents from statistics and automation. Periods are a reading aid and vary by region.

- **Dates** follow the event named in the title. Separate a rollout from later findings. Year-only dates appear at the start of that year. Seasonal dates are approximate.
- **Observed effects** should identify the population, comparison and time window. Prefer original studies, laws, archives and first-party records. Identify company claims and preliminary studies. Findings from a single setting may not travel.
- **Outlooks** are conditional. Update the original event when evidence arrives. Give a consequential follow-up its own entry. Git history preserves earlier editions.
- **Sources** are counted by distinct URL. A journal page and a public abstract may cover the same study. Some publications require a subscription. The offline reader includes the text and citations. External sources require internet access.

## 更新方法 · Updating the project

[overview.json](overview.json) 管理分期、六种事件类别和问题目录。[records](records) 保存双语条目。保留已有的 `id`，将新的来源补在 `sources` 中。每组文字依次为中文和英文。`kind` 从 1 开始，`topics` 对应问题编号，一件事可以属于多个主题。`refs` 选出支持本章结论的事件。[bookmarks.json](bookmarks.json) 保存旧版章节地址对应的事件，便于读者沿用收藏的链接。

The overview defines periods, event categories and questions. Each record pairs Chinese with English and has a stable ID. Use one-based category and topic numbers. Each chapter cites its most relevant event IDs through `refs`. Earlier chapter paths remain available via the bookmarks map.

在仓库根目录用 Python 3.9 或以上版本生成并检查全部页面。Run both commands from the repository root with Python 3.9 or later. Only the standard library is needed.

```sh
python3 src/build.py
python3 src/check.py
```
