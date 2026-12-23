[问题目录](../../README.md#questions) · [中文全文](../../zh-CN.md#business) · [English](../en/10-business.md#business)

<a name="business"></a>

# 10 · AI 如何影响企业竞争？

> 调用现成服务让小团队更快推出功能，下载开放权重则让团队有机会自己运行和修改模型。两条路径分别要承担供应商依赖和自建运维的成本。

本章收录 2 件大事　·　截至 2026 年 12 月 23 日

- [小公司要做 AI 产品，需要自己训练模型吗？](#gpt-3)
- [能下载模型，企业就能摆脱供应商依赖吗？](#deepseek)

<a name="gpt-3"></a>

## 10.1　小公司要做 AI 产品，需要自己训练模型吗？

**开发者可以直接调用现成模型，把精力用在产品上，代价是依赖外部服务。**

**2020 · GPT-3 论文发表，OpenAI 推出模型接口**　2020 年，GPT-3 论文展示了如何在输入中给出少量示例，让同一个模型完成多种文字任务。OpenAI 同年推出开发接口，团队可以按需调用模型。

**已经发生的影响**　到 2021 年 3 月，OpenAI 报告已有超过 300 个应用通过接口使用 GPT-3，提供搜索、对话和文本补全等功能。小团队可以直接开发产品，省去从头训练模型的步骤。接入数量无法反映这些产品是否盈利。

**潜在长期影响**　如果许多产品依赖同一供应商，调价、服务中断或模型退役就可能同时影响多家公司。能把数据和测试迁往另一家服务的团队，谈判时可能更有余地。

**证据** · 研究论文与厂商统计　[GPT-3 原始论文](https://arxiv.org/abs/2005.14165) · [OpenAI · 接口发布](https://openai.com/index/openai-api/) · [OpenAI · 2021 年应用数据](https://openai.com/index/gpt-3-apps/)

**接着读**　[能下载模型，企业就能摆脱供应商依赖吗？](#deepseek) · [同样几个关键词，搜索引擎怎么判断谁去哪里？](04-information.md#transformer)

[English](../en/10-business.md#gpt-3) · [回到本章](#business) · [问题目录](../../README.md#questions)

<a name="deepseek"></a>

## 10.2　能下载模型，企业就能摆脱供应商依赖吗？

**企业可以选择部署地点，也能借助模型训练其他系统。运行所需的芯片、工程人员和评测仍然要花钱。**

**2025 · DeepSeek-R1 开放推理模型权重**　2025 年 1 月，中国团队 DeepSeek 发布 R1。原版模型权重采用 MIT 许可，允许其他团队下载、修改、商用，并用它生成的答案训练其他模型。仅凭权重仍无法还原完整的训练数据。

**已经发生的影响**　微软当月就通过 Azure AI Foundry 和 GitHub Models 提供 R1。英伟达随后披露，其一款模型的训练材料包括 R1 更新版生成的 500 万条回答。到 2026 年 11 月 23 日当周，所有开放权重模型合计占 OpenRouter 平台处理的文本单位（词元）总量的 78%。这一比例只反映该平台流量，不能换算成全球用户份额。

**潜在长期影响**　若本地团队有足够算力和评测能力，医院、学校和企业可能更容易更换供应商或在本地部署模型。模型衍生版本越多，追踪错误来源、通知使用者更新也越困难。

**证据** · 模型许可与行业数据　[DeepSeek · 模型与许可](https://huggingface.co/deepseek-ai/DeepSeek-R1) · [微软 · 上线记录](https://azure.microsoft.com/en-us/blog/deepseek-r1-is-now-available-on-azure-ai-foundry-and-github/) · [英伟达 · 训练数据说明](https://huggingface.co/nvidia/OpenReasoning-Nemotron-32B) · [OpenRouter · 2026 年流量](https://openrouter.ai/state-of-ai/2026)

**接着读**　[小公司要做 AI 产品，需要自己训练模型吗？](#gpt-3) · [AI 写完代码，程序员还要做什么？](01-work.md#coding-agents)

[English](../en/10-business.md#deepseek) · [回到本章](#business) · [问题目录](../../README.md#questions)

---

[上一章 · AI 如何影响科学研究？](09-research.md)　|　[后记 · 人工智能与能源](../../zh-CN.md#afterword)
