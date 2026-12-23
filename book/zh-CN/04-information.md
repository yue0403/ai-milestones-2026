[问题目录](../../README.md#questions) · [中文全文](../../zh-CN.md#information) · [English](../en/04-information.md#information)

<a name="information"></a>

# 04 · AI 如何影响我们看到的内容？

> 自动描述和翻译让更多人接触到原本看不见、读不懂的内容。推荐和搜索系统还会决定哪些内容排在前面，影响读者把时间和注意力给谁。

本章收录 4 件大事　·　截至 2026 年 12 月 23 日

- [看不见屏幕上的照片，能知道里面有什么吗？](#imagenet)
- [我没关注的人，为什么总出现在首页？](#feeds)
- [一篇文章没有中文版，谁在帮读者跨过语言障碍？](#translation)
- [同样几个关键词，搜索引擎怎么判断谁去哪里？](#transformer)

<a name="imagenet"></a>

## 04.1　看不见屏幕上的照片，能知道里面有什么吗？

**图像识别可以让屏幕阅读器报出可能出现的物体，照片背后的故事仍需要人来补充。**

**2012 · AlexNet 在 ImageNet 图像识别赛中胜出**　多伦多大学团队用图形处理器训练深层卷积网络。按赛事组织者列出的相同训练数据口径，冠军的前五候选错误率为 16.4%，第二名为 26.2%。这个指标统计正确类别未进入前五个答案的图片比例。

**已经发生的影响**　深度学习迅速改变了计算机视觉研究。一个直接惠及用户的后续应用出现在 2016 年。当年 Facebook 开始为照片自动生成替代文字，盲人用户通过屏幕阅读器就能听到照片里可能有哪些物体。

**潜在长期影响**　如果设备能在本地可靠地识别环境，视障人士可能更独立地获取标牌和物品信息。系统也需要在拿不准时明确提示，尤其是在涉及出行安全的场景。

**证据** · 竞赛数据与产品记录　[AlexNet 论文](https://proceedings.neurips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) · [赛事回顾 · 表 5](https://arxiv.org/pdf/1409.0575) · [Facebook · 照片替代文字](https://about.fb.com/news/2016/04/using-artificial-intelligence-to-help-blind-people-see-facebook/)

**接着读**　[一篇文章没有中文版，谁在帮读者跨过语言障碍？](#translation) · [一个模型总体准确，为什么有人总被分错？](07-power.md#gender-shades)

[English](../en/04-information.md#imagenet) · [回到本章](#information) · [问题目录](../../README.md#questions)

<a name="feeds"></a>

## 04.2　我没关注的人，为什么总出现在首页？

**推荐系统会从订阅列表之外挑选内容。调整排序方式，会改变人们看到什么以及花多少时间观看。**

**2016 · YouTube 披露深度学习推荐系统**　YouTube 的研究团队公开了平台挑选视频的两个步骤。一个模型从海量视频中选出候选内容，另一个模型决定每位观众先看见什么。

**已经发生的影响**　到 2021 年，YouTube 称推荐带来的观看量已超过订阅或搜索。其他平台的实验还揭示了排序对公共讨论的影响。一项于 2023 年在美国开展、2026 年发表的实验发现，X 用户从时间顺序切换到算法排序后，参与度上升，对部分议题的看法更趋保守，党派认同则没有显著变化。

**潜在长期影响**　若平台允许用户选择排序目标，创作者可能更愿意为特定社群长期服务。监管者要判断推荐是否加剧分化，需要分别考察平台、受众和时间跨度。

**证据** · 平台记录与随机实验　[YouTube · 推荐系统论文](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/) · [YouTube · 观看来源](https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/) · [Nature · 2026 年发表的 X 平台实验](https://www.nature.com/articles/s41586-026-10098-2)

**接着读**　[同样几个关键词，搜索引擎怎么判断谁去哪里？](#transformer) · [视频没有 AI 标识，就说明是真实拍摄的吗？](05-trust.md#labels)

[English](../en/04-information.md#feeds) · [回到本章](#information) · [问题目录](../../README.md#questions)

<a name="translation"></a>

## 04.3　一篇文章没有中文版，谁在帮读者跨过语言障碍？

**机器翻译已经参与百科全书的编写，选词、事实和语境仍要依靠懂当地语言的人审校。**

**2016 · 神经机器翻译进入大众服务**　2016 年 11 月，谷歌翻译将英语与中文、法语等八种语言之间的双向翻译切换到神经网络系统。这些语言对当时覆盖该服务超过 35% 的翻译请求。

**已经发生的影响**　到 2024 年，谷歌一次增加了 110 种语言，包括粤语和沃洛夫语。另一套系统 NLLB-200 上线四个月后，维基媒体统计的已发布译文中有 3.8% 用过它。读者能用更多语言查阅资料，编辑也开始借助模型写作。

**潜在长期影响**　如果本地社群能参与术语选择和校对，小语种教材和公共服务信息的更新可能加快。缺乏母语审校时，一处误译也可能随转载长期流传。

**证据** · 上线记录与使用数据　[谷歌 · 2016 年上线记录](https://blog.google/products/translate/found-translation-more-accurate-fluent-sentences-google-translate/) · [谷歌 · 2024 年语种扩展](https://blog.google/products/translate/google-translate-new-languages-2024/) · [Nature · NLLB-200 与维基百科](https://www.nature.com/articles/s41586-024-07335-x)

**接着读**　[同样几个关键词，搜索引擎怎么判断谁去哪里？](#transformer) · [看不见屏幕上的照片，能知道里面有什么吗？](#imagenet)

[English](../en/04-information.md#translation) · [回到本章](#information) · [问题目录](../../README.md#questions)

<a name="transformer"></a>

## 04.4　同样几个关键词，搜索引擎怎么判断谁去哪里？

**词之间的关系能改变整个问题的含义。一个介词就可能决定搜索返回哪国的签证要求。**

**2017 · 《Attention Is All You Need》提出 Transformer**　《Attention Is All You Need》提出 Transformer 架构。它让模型能在一句话中直接衡量不同词之间的关系，团队最初用翻译任务展示了这种方法。

**已经发生的影响**　谷歌用基于 Transformer 的 BERT 改进搜索。以签证问题为例，系统能更好地区分“巴西人去美国”和“美国人去巴西”。据谷歌披露，到 2020 年，几乎每次英语搜索都会用到 BERT。后来，GPT-4 也沿用了 Transformer 架构来生成文本。

**潜在长期影响**　当搜索系统越来越多地代用户综合答案时，读者可能更容易提出复杂问题，却更难看见不同来源间的分歧。能否回到原文核查，将影响作者获得的关注和读者纠错的机会。

**证据** · 论文与搜索实例　[Transformer 原始论文](https://arxiv.org/abs/1706.03762) · [谷歌 · 搜索实例](https://blog.google/products/search/search-language-understanding-bert/) · [谷歌 · BERT 使用范围](https://blog.google/products/search/search-on/) · [GPT-4 技术报告](https://arxiv.org/pdf/2303.08774)

**接着读**　[一篇文章没有中文版，谁在帮读者跨过语言障碍？](#translation) · [小公司要做 AI 产品，需要自己训练模型吗？](10-business.md#gpt-3)

[English](../en/04-information.md#transformer) · [回到本章](#information) · [问题目录](../../README.md#questions)

---

[上一章 · AI 如何影响创作与版权？](03-creation.md)　|　[下一章 · AI 如何影响我们对音视频的信任？](05-trust.md)
