[问题目录](../../README.md#questions) · [中文全文](../../zh-CN.md#power) · [English](../en/07-power.md#power)

<a name="power"></a>

# 07 · AI 如何影响公平与隐私？

> 一项总体准确率会掩盖某些人群更高的错误率。一次错误会不会变成公开指控，还取决于工作人员怎样处理警报、有没有人复核和申诉。

本章收录 3 件大事　·　截至 2026 年 12 月 23 日

- [一个模型总体准确，为什么有人总被分错？](#gender-shades)
- [进店买东西却被系统认错，谁来承担后果？](#rite-aid)
- [招聘系统、聊天机器人和通用模型都受同样的约束吗？](#ai-act)

<a name="gender-shades"></a>

## 07.1　一个模型总体准确，为什么有人总被分错？

**把不同肤色和性别的人放在一起算平均数，人数较少群体的错误可能被掩盖。**

**2018 · Gender Shades 评估商业人脸分析系统**　研究者 Joy Buolamwini 和 Timnit Gebru 按肤色与性别交叉分组，测试三个商业系统对人脸图像进行二元性别分类的表现。这项测试测量的是性别分类，不能用来推算身份比对的错误率。

**已经发生的影响**　在这组测试里，深色皮肤女性组的最高错误率为 34.7%，浅色皮肤男性组为 0.8%。后续研究发现，IBM、微软和旷视均在七个月内更新了系统，复测时各系统的群体差距都缩小了。

**潜在长期影响**　如果采购方要求按人群披露表现，受影响者将更容易质疑系统的使用决定。即使各组误差相近，公众仍需决定某项用途是否合理，以及谁能拒绝被分析。

**证据** · 独立审计与复测　[原始审计 · PMLR](https://proceedings.mlr.press/v81/buolamwini18a.html) · [AIES · 厂商更新与复测](https://dam-prod.media.mit.edu/x/2019/01/24/AIES-19_paper_223.pdf)

**接着读**　[进店买东西却被系统认错，谁来承担后果？](#rite-aid) · [看不见屏幕上的照片，能知道里面有什么吗？](04-information.md#imagenet)

[English](../en/07-power.md#gender-shades) · [回到本章](#power) · [问题目录](../../README.md#questions)

<a name="rite-aid"></a>

## 07.2　进店买东西却被系统认错，谁来承担后果？

**顾客可能当场遭到质疑，商家也可能因缺少防护措施而被限制使用人脸识别。**

**2023–2024 · 美国 Rite Aid 零售人脸识别案**　2023 年 12 月，美国联邦贸易委员会对连锁药店 Rite Aid 提起诉讼，指控其在使用人脸识别防盗时缺少必要的防护措施。这个系统试图比对身份，任务与Gender Shades 研究中的性别分类不同。

**已经发生的影响**　据起诉书，错误警报曾导致顾客被跟踪、搜查或当众指责。2024 年的和解令规定，被告五年内不得在适用的零售场景使用或协助部署人脸识别或分析系统。被告没有承认上述指控。

**潜在长期影响**　如果商家记录每次误报如何处理，顾客就可能更容易申请复核。要减少伤害，还得看店员在采取行动前是否需要独立证据。

**证据** · 监管指控与法院命令　[美国联邦贸易委员会 · 起诉说明](https://www.ftc.gov/news-events/news/press-releases/2023/12/rite-aid-banned-using-ai-facial-recognition-after-ftc-says-retailer-deployed-technology-without) · [联邦法院 · 和解令与附件 A](https://www.ftc.gov/system/files/ftc_gov/pdf/DE019-StipulatedOrderforPermanentInjunctionandOtherRelief.pdf)

**接着读**　[一个模型总体准确，为什么有人总被分错？](#gender-shades) · [招聘系统、聊天机器人和通用模型都受同样的约束吗？](#ai-act)

[English](../en/07-power.md#rite-aid) · [回到本章](#power) · [问题目录](../../README.md#questions)

<a name="ai-act"></a>

## 07.3　招聘系统、聊天机器人和通用模型都受同样的约束吗？

**欧盟根据用途和角色分配义务。判断一项要求今天是否适用，还得看具体条款的生效安排。**

**2024–2026 · 欧盟《人工智能法》分阶段适用**　欧盟《人工智能法》于 2024 年 8 月 1 日生效，按用途及风险规定责任。首批禁令于 2025 年 2 月开始适用，通用 AI 模型的相关义务于同年 8 月起分阶段实施。例如，招聘中的简历筛选可能被归入高风险用途，聊天机器人的典型要求则是告知用户正在与 AI 互动。

**已经发生的影响**　谷歌、微软、Mistral 和 OpenAI 等公司签署了自愿性的通用 AI 行为准则，为合规提供共同的文档规范。多数条款从 2026 年 8 月 2 日起适用。根据 7 月生效的修法，附件三所列高风险系统的相关规则推迟至 2027 年 12 月，附件一所涉产品中的高风险系统推迟至 2028 年 8 月。

**潜在长期影响**　供应商若在多个市场沿用同一套记录，其他国家的采购方也可能更容易比较产品。固定合规成本对小型机构的影响可能更大，实施效果还要看审查与申诉能否真正纠正损害。

**证据** · 欧盟法规与实施记录　[欧盟委员会 · 实施时间表](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) · [2026 年修法与延期](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force) · [行为准则与签署方](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai)

**接着读**　[进店买东西却被系统认错，谁来承担后果？](#rite-aid) · [视频没有 AI 标识，就说明是真实拍摄的吗？](05-trust.md#labels)

[English](../en/07-power.md#ai-act) · [回到本章](#power) · [问题目录](../../README.md#questions)

---

[上一章 · AI 如何影响就医和体检？](06-health.md)　|　[下一章 · AI 如何影响防灾和农业？](08-climate.md)
