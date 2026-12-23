# 编写与维护 · Editorial notes

[阅读目录 · Contents](../README.md)　·　[中文版](../zh-CN.md)　·　[English](../en.md)

## 选什么，怎样写

从读者可能遇到的情境写起。交代当时的问题、当事人怎样做、谁的处境发生了变化。写到数字时说明比较对象和衡量的结果。

优先收录已有应用、制度变动或公共讨论记录的事件。若一项重要进展还缺少后续证据，先记发生了什么和哪些具体影响值得观察。为说明技术的来路，时间线也收录统计决策、自动化设备等相邻领域的先例。分期是查阅线索，各地的发展节奏并不一致。

- **时间**　标题写的是哪件事，日期就对应哪件事。区分试验启动、结果公布和后续随访。日期只写到史料能支持的精度。同一年内仅知年份的事件排在该年开头，季节只用于大致排序。
- **已经发生的影响**　优先引用原始论文、法律文本、档案和当事机构记录。写清样本、地区、比较对象和观察时间。平台统计、公司披露和工作论文要标明出处。一个地区的变化不能代表全球。
- **潜在影响**　只有存在具体、可检验的后续问题时才写。后续有了证据，回到原条目更新实际影响。若新证据本身具有历史意义，另立条目。旧版可在 Git 历史中查阅。
- **来源**　链接数按不同网址计算，一篇论文的期刊页和公开摘要可能各占一个链接。部分出版物需要订阅。离线版保存正文与出处，访问外部原文需要联网。

## Selection and evidence

Describe the original problem, what people did and whose experience changed. Explain what a result measures and what it was compared with.

Give priority to changes in research, daily practice, institutions or public debate. For a significant new event without follow-up evidence, describe the facts and the outcomes worth tracking. The timeline also includes precedents from statistics and automation. Periods are a reading aid and vary by region.

- **Dates** follow the event named in the title. Separate a rollout from later findings. Year-only dates appear at the start of that year. Seasonal dates are approximate.
- **Observed effects** should identify the population, comparison and time window. Prefer original studies, laws, archives and first-party records. Identify company claims and preliminary studies. Findings from a single setting may not travel.
- **Potential effects** are optional. Include a conditional claim only when there is a specific outcome to track. Update the original event when evidence arrives. Give a consequential follow-up its own entry. Git history preserves earlier editions.
- **Sources** are counted by distinct URL. A journal page and a public abstract may cover the same study. Some publications require a subscription. The offline reader includes the text and citations. External sources require internet access.

## 怎样判断“待观察” · When evidence is pending

事件是否发生、结果是否已知，分开判断。按每个影响领域分别归类。同一年内的事件也可能有不同的证据状况。

- 印度农民在调查中报告调整了播种安排。农业篇记录这项结果，收入篇标“待观察”，因为调查未证明收入增加。
- 丹麦研究未测出平均收入显著变化。这是有范围限制的观察结果，收入篇保留它。不能据此说所有人的收入都没变。
- 编程智能体提交了多少改动已有统计。它是否节省了整个团队的工时仍待验证，因此提交数写在事件里，工时影响只列为可能。

Classify each topic separately. The date alone does not decide the evidence level. Farmers reported changing planting decisions in India, while the effect on income is still open. A Danish study finding no significant average earnings effect counts as evidence within its sample. A count of software changes submitted by agents cannot establish time saved by a whole team.

## 更新方法 · Updating the project

[overview.json](overview.json) 管理分期、六种事件类别和问题目录。[records](records) 保存双语条目。保留已有的 `id`，将新的来源补在 `sources` 中。每组文字依次为中文和英文。`kind` 从 1 开始。

- 已有证据时，填写 `now` 和对应的问题编号 `topics`。
- 有潜在影响时，填写 `future` 和 `potentialTopics`。若只有潜在影响，`topics` 留空数组，省略 `now`。两类内容至少选一类。
- 只在 `potentialTopics` 中出现的主题标为“待观察”。补充证据后，更新相应领域及文字。章节的 `refs` 只能引用该领域已有观察结果的事件。请在中英文 `now` 正文的对应叙述处用 Markdown 链到这些条目的锚点。

[bookmarks.json](bookmarks.json) 保存旧版章节地址对应的事件，便于读者沿用收藏的链接。

The overview defines periods, event categories and questions. Each record pairs Chinese with English and has a stable ID. Use one-based category and topic numbers. Pair `now` with `topics` for documented effects and `future` with `potentialTopics` for conditional ones. Use at least one pair. Where all effects are pending, leave `topics` as an empty array and omit `now`. Only links in `topics` can support chapter evidence through `refs`. Link these event IDs inline in both language versions of the chapter’s `now` paragraphs using standard Markdown anchors. Earlier chapter paths remain available via the bookmarks map.

在仓库根目录用 Python 3.9 或以上版本生成并检查全部页面。Run both commands from the repository root with Python 3.9 or later. Only the standard library is needed.

```sh
python3 src/build.py
python3 src/check.py
```
