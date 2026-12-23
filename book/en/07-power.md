[Contents](../../README.md#questions) · [Full edition](../../en.md#power) · [简体中文](../zh-CN/07-power.md#power)

<a name="power"></a>

# 07 · How does AI affect fairness and privacy?

> An overall accuracy figure can hide higher error rates for some groups. Whether a false alert becomes a public accusation depends on how staff respond, who checks the result and how people can challenge it.

3 milestones · Through 23 December 2026

- [How can a model look accurate yet fail some groups often?](#gender-shades)
- [What happens when a store wrongly flags a shopper?](#rite-aid)
- [Do hiring tools, chatbots and general-purpose models face the same rules?](#ai-act)

<a name="gender-shades"></a>

## 07.1　How can a model look accurate yet fail some groups often?

**An average across skin tones and genders can conceal frequent errors in a smaller group.**

**2018 · Gender Shades audits commercial face analysis**　Joy Buolamwini and Timnit Gebru tested three commercial systems that assigned binary gender labels to faces. They broke results down by both skin tone and gender. This task does not measure how often a system misidentifies a person.

**Observed impact** Across the systems, error rates in the test reached 34.7% for darker-skinned women and at most 0.8% for lighter-skinned men. A follow-up found that IBM, Microsoft and Megvii all released updates within seven months. The gaps narrowed on retesting for all three.

**Long-term outlook** If purchasers require results by group, people affected by a system may find it easier to challenge its deployment. Even with similar error rates, communities will still have to decide which uses are legitimate and who can opt out.

**Evidence** · Independent audit and retest　[Original audit · PMLR](https://proceedings.mlr.press/v81/buolamwini18a.html) · [AIES · vendor updates and retesting](https://dam-prod.media.mit.edu/x/2019/01/24/AIES-19_paper_223.pdf)

**Related questions** [What happens when a store wrongly flags a shopper?](#rite-aid) · [How can someone who cannot see a photo find out what is in it?](04-information.md#imagenet)

[简体中文](../zh-CN/07-power.md#gender-shades) · [Chapter top](#power) · [Contents](../../README.md#questions)

<a name="rite-aid"></a>

## 07.2　What happens when a store wrongly flags a shopper?

**Shoppers can face accusations on the spot. A retailer can also lose permission to use the system if safeguards fail.**

**2023–2024 · The Rite Aid facial recognition case in the US**　In December 2023 the US Federal Trade Commission brought a case against pharmacy chain Rite Aid over alleged failures to protect customers using its theft-prevention system. The system matched identities, a different task from the gender classification tested in Gender Shades.

**Observed impact** The complaint described customers being followed, searched or publicly accused after false alerts. A 2024 stipulated order barred the defendants from using or helping deploy facial recognition or analysis systems in covered retail settings for five years. The defendants did not admit the allegations.

**Long-term outlook** Keeping records of disputed alerts could help customers obtain a review. Preventing harm will also depend on whether staff need independent evidence before acting.

**Evidence** · Allegations and court order　[FTC · allegations](https://www.ftc.gov/news-events/news/press-releases/2023/12/rite-aid-banned-using-ai-facial-recognition-after-ftc-says-retailer-deployed-technology-without) · [Federal court · order and Attachment A](https://www.ftc.gov/system/files/ftc_gov/pdf/DE019-StipulatedOrderforPermanentInjunctionandOtherRelief.pdf)

**Related questions** [How can a model look accurate yet fail some groups often?](#gender-shades) · [Do hiring tools, chatbots and general-purpose models face the same rules?](#ai-act)

[简体中文](../zh-CN/07-power.md#rite-aid) · [Chapter top](#power) · [Contents](../../README.md#questions)

<a name="ai-act"></a>

## 07.3　Do hiring tools, chatbots and general-purpose models face the same rules?

**EU duties differ by use and by the role of the organisation. The timetable for each provision determines whether it applies today.**

**2024–2026 · The EU AI Act takes effect in stages**　The EU AI Act entered into force on 1 August 2024, assigning duties according to use and risk. The first prohibitions began to apply in February 2025. Obligations for general-purpose AI models began to apply that August. For example, CV screening in recruitment can count as high risk. A typical duty for chatbots is to disclose that the user is interacting with AI.

**Observed impact** Google, Microsoft, Mistral, OpenAI and others signed a voluntary code of practice that gives providers a common way to document compliance. The Act became generally applicable on 2 August 2026. A July amendment deferred rules for Annex III high-risk systems to December 2027 and those for high-risk systems in Annex I products to August 2028.

**Long-term outlook** Suppliers may reuse documentation across markets, making products easier for buyers elsewhere to compare. Fixed compliance costs could weigh more heavily on smaller providers. The practical value of oversight will depend on whether reviews and complaints lead to remedies.

**Evidence** · EU rules and implementation　[European Commission · timeline](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) · [2026 amendment and deferrals](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force) · [Code and signatories](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai)

**Related questions** [What happens when a store wrongly flags a shopper?](#rite-aid) · [Does an unlabelled video prove a real camera captured it?](05-trust.md#labels)

[简体中文](../zh-CN/07-power.md#ai-act) · [Chapter top](#power) · [Contents](../../README.md#questions)

---

[Previous · How does AI affect health care and screening?](06-health.md)　|　[Next · How does AI affect disaster preparedness and farming?](08-climate.md)
