# 维护说明 · Updating the guide

中英文共用 [guide.json](guide.json)。每对文字的第一项是简体中文，第二项是英文。条目按起始年份排列，章节按读者问题排列。保留已有的 `id`，旧链接才能继续使用。

更新资料时请注明研究对象、地区、时间和比较基准。把已经观察到的结果写在 `now`，把有条件的长期判断写在 `future`。更新截止日期前请核对涉及的法规时间和研究版本。

Both editions use [guide.json](guide.json). Each text pair holds Simplified Chinese followed by English. Keep entries in chronological order, provide links to original evidence and retain existing IDs so bookmarks keep working. Specify populations, time periods and comparison groups. Keep observed results in `now` and conditional projections in `future`.

在仓库根目录运行以下命令，可重新生成首页、分章、两种语言的全文及离线版。Run this command at the repository root with Python 3.9 or later. It rebuilds the index, chapters, full editions and offline reader using the standard library.

```sh
python3 src/build.py
```

[返回目录 · Back to contents](../README.md#questions)
