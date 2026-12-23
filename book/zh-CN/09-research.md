[问题目录](../../README.md#questions) · [中文全文](../../zh-CN.md#research) · [English](../en/09-research.md#research)

<a name="research"></a>

# 09 · AI 如何影响科学研究？

> 共同的研究议题让不同学科交流方法，训练算法让机器从样本里学规律，开放数据库让全球实验室共享预测。科学家仍要判断哪些结论值得做实验验证。

本章收录 3 件大事　·　截至 2026 年 12 月 23 日

- [把许多研究叫作“人工智能”，有什么用？](#dartmouth)
- [机器怎么学会认字，不用人写下每一条规则？](#backprop)
- [实验室没有昂贵的设备，也能研究蛋白质结构吗？](#alphafold)

<a name="dartmouth"></a>

## 09.1　把许多研究叫作“人工智能”，有什么用？

**研究语言、推理和机器学习的人有了共同的学术会议和讨论空间。**

**1956 · 达特茅斯夏季研究项目**　麦卡锡、明斯基、罗切斯特和香农在 1955 年的提案中使用了“人工智能”一词。次年夏天，研究者在达特茅斯学院聚集，讨论机器能否学习、使用语言和解决问题。

**已经发生的影响**　分散的研究有了共同的学科身份。到 1969 年，首届国际人工智能联合会议已把机器人控制、语言分析和定理证明等工作编入同一份论文集，研究者可以跨领域比较方法。

**潜在长期影响**　如果大学和资助机构继续把差异很大的任务归入 AI，跨学科合作会更容易。评审若只看一套通用成绩，语言保护、无障碍等需要专门评价的工作也可能被低估。

**证据** · 提案与会议档案　[1955 年提案原文](https://ojs.aaai.org/aimagazine/index.php/aimagazine/article/view/1904) · [AI Magazine · 会议回顾](https://ojs.aaai.org/aimagazine/index.php/aimagazine/article/view/1911) · [首届 IJCAI 论文集](https://ijcai.org/proceedings/1969/)

**接着读**　[机器怎么学会认字，不用人写下每一条规则？](#backprop)

[English](../en/09-research.md#dartmouth) · [回到本章](#research) · [问题目录](../../README.md#questions)

<a name="backprop"></a>

## 09.2　机器怎么学会认字，不用人写下每一条规则？

**让模型根据错误反复调整，它就能从样本中找出有用的笔画特征。这种方法后来进入银行的支票处理流程。**

**1986 · 反向传播论文推动多层网络训练**　鲁梅尔哈特、辛顿和威廉斯展示了如何把输出误差逐层传回网络，让中间层自行学到对任务有用的特征。这篇论文推动了已有方法的普及。

**已经发生的影响**　识别手写数字时，工程师可以用样本训练系统，减少逐条编写笔画规则的工作。到 1998 年，杨立昆等人报告，一套采用这类训练方法的商业系统每月已能读取上百万张银行支票。

**潜在长期影响**　档案馆若能收集足够的地方文字样本，更多手稿可能变得可检索。训练集中少见的写法也最容易漏检，因此原件和人工校订通道仍然重要。

**证据** · 原始论文与商业应用　[Nature · 1986 年论文](https://www.nature.com/articles/323533a0) · [IEEE · 文档识别应用](https://leon.bottou.org/publications/pdf/ieee-1998.pdf) · [Nature · 深度学习综述](https://www.nature.com/articles/nature14539)

**接着读**　[看不见屏幕上的照片，能知道里面有什么吗？](04-information.md#imagenet) · [实验室没有昂贵的设备，也能研究蛋白质结构吗？](#alphafold)

[English](../en/09-research.md#backprop) · [回到本章](#research) · [问题目录](../../README.md#questions)

<a name="alphafold"></a>

## 09.3　实验室没有昂贵的设备，也能研究蛋白质结构吗？

**研究者可以先查询公开的结构预测，筛选值得检验的问题。确认具体结构还要靠实验证据。**

**2020–2021 · AlphaFold2 与开放蛋白质结构数据库**　2020 年，AlphaFold2 在国际蛋白质结构预测盲测 CASP14 中大幅领先。2021 年，DeepMind 与欧洲生物信息学研究所将首批预测结果放入开放数据库。

**已经发生的影响**　到 2024 年，数据库已收录超过 2.14 亿个预测结构，并与 UniProt 等常用数据库连接。诺贝尔奖委员会当年指出，已有来自 190 个国家的 200 多万人使用 AlphaFold2。研究者可以在设计实验前先查阅结构假说。

**潜在长期影响**　如果科研团队能把预测与独立实验结合，设备有限的实验室也可能更早参与研究选题。若把低置信度区域当成实测结构，一次错误就可能沿着共享数据库传播。

**证据** · 盲测与数据库统计　[Nature · CASP14 评估](https://www.nature.com/articles/s41586-021-03819-2) · [数据库论文 · 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10767828/) · [诺贝尔化学奖委员会 · 使用范围](https://www.nobelprize.org/prizes/chemistry/2024/press-release/)

**接着读**　[机器怎么学会认字，不用人写下每一条规则？](#backprop) · [医生少读一些片子，会漏掉更多乳腺癌吗？](06-health.md#screening)

[English](../en/09-research.md#alphafold) · [回到本章](#research) · [问题目录](../../README.md#questions)

---

[上一章 · AI 如何影响防灾和农业？](08-climate.md)　|　[下一章 · AI 如何影响企业竞争？](10-business.md)
