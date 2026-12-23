[Contents](../../README.md#questions) · [Full edition](../../en.md#information) · [简体中文](../zh-CN/04-information.md#information)

<a name="information"></a>

# 04 · How does AI shape access to information?

> Descriptions and translations open material to people who could not see or read it before. Search and recommendation systems also rank that material, influencing where readers direct their time and attention.

4 milestones · Through 23 December 2026

- [How can someone who cannot see a photo find out what is in it?](#imagenet)
- [Why do I keep seeing people I never followed?](#feeds)
- [Who makes an article accessible in another language?](#translation)
- [How can a search engine tell who is travelling where?](#transformer)

<a name="imagenet"></a>

## 04.1　How can someone who cannot see a photo find out what is in it?

**Image recognition can tell a screen reader which objects are likely to appear. A person can supply the story behind them.**

**2012 · AlexNet wins the ImageNet challenge**　A Toronto team trained a deep convolutional network using graphics processors. With the same training data, the winning entry missed the correct label in its top five guesses 16.4% of the time, compared with 26.2% for the runner-up.

**Observed impact** Deep learning changed computer vision research. One later use reached people who could not see the images on their screens. In 2016 Facebook began generating alternative text so a screen reader could describe objects likely to be in a photo.

**Long-term outlook** Reliable on-device vision could help people with visual impairments read signs and identify objects independently. Clear warnings about uncertainty would matter most when an error could put a traveller at risk.

**Evidence** · Benchmark and rollout　[AlexNet paper](https://proceedings.neurips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html) · [Challenge review · table 5](https://arxiv.org/pdf/1409.0575) · [Facebook · automatic alt text](https://about.fb.com/news/2016/04/using-artificial-intelligence-to-help-blind-people-see-facebook/)

**Related questions** [Who makes an article accessible in another language?](#translation) · [How can a model look accurate yet fail some groups often?](07-power.md#gender-shades)

[简体中文](../zh-CN/04-information.md#imagenet) · [Chapter top](#information) · [Contents](../../README.md#questions)

<a name="feeds"></a>

## 04.2　Why do I keep seeing people I never followed?

**Platforms select material beyond subscriptions. Changing the order can affect both what people see and how much time they spend on it.**

**2016 · YouTube describes its neural recommender**　YouTube researchers described two decisions their service made for each viewer. One network picked candidates from a vast catalogue and another ranked the videos the viewer would see first.

**Observed impact** By 2021 YouTube reported that recommendations drove more viewing than subscriptions or search. Separate evidence shows why ranking matters for public debate. A US experiment conducted in 2023 and published in 2026 found that switching X users from chronological to algorithmic feeds raised engagement and shifted some views in a conservative direction, with no significant change in party identification.

**Long-term outlook** If people can choose what a feed optimises for, creators may have stronger reasons to serve a particular community over time. Assessing effects on polarisation will require studies specific to each platform, audience and time span.

**Evidence** · Platform data and experiment　[YouTube · system paper](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/) · [YouTube · viewing sources](https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/) · [Nature · X experiment published in 2026](https://www.nature.com/articles/s41586-026-10098-2)

**Related questions** [How can a search engine tell who is travelling where?](#transformer) · [Does an unlabelled video prove a real camera captured it?](05-trust.md#labels)

[简体中文](../zh-CN/04-information.md#feeds) · [Chapter top](#information) · [Contents](../../README.md#questions)

<a name="translation"></a>

## 04.3　Who makes an article accessible in another language?

**Machine translation helps editors publish encyclopaedia articles. Fluent speakers still bring judgement about terminology, facts and context.**

**2016 · Neural translation reaches a mass audience**　In November 2016 Google Translate rolled out neural translation between English and eight other languages, including Chinese and French, in both directions. Those language pairs accounted for over 35% of queries on the service.

**Observed impact** In 2024 Google added 110 languages in one expansion, including Cantonese and Wolof. Four months after a different system, NLLB-200, launched, it had helped produce 3.8% of published translations in Wikimedia’s analysis. Translation tools were helping people publish as well as read.

**Long-term outlook** Local review of vocabulary and translations could speed up updates to school materials and public notices in underserved languages. Without fluent reviewers, a mistranslation could persist through many rounds of republication.

**Evidence** · Rollout and usage data　[Google · 2016 rollout](https://blog.google/products/translate/found-translation-more-accurate-fluent-sentences-google-translate/) · [Google · 2024 expansion](https://blog.google/products/translate/google-translate-new-languages-2024/) · [Nature · NLLB-200 and Wikipedia](https://www.nature.com/articles/s41586-024-07335-x)

**Related questions** [How can a search engine tell who is travelling where?](#transformer) · [How can someone who cannot see a photo find out what is in it?](#imagenet)

[简体中文](../zh-CN/04-information.md#translation) · [Chapter top](#information) · [Contents](../../README.md#questions)

<a name="transformer"></a>

## 04.4　How can a search engine tell who is travelling where?

**A single preposition can change which country’s visa rules are relevant. A model can use the surrounding words to recover that relationship.**

**2017 · Attention Is All You Need introduces the Transformer**　The paper “Attention Is All You Need” introduced the Transformer. It let a model weigh relationships between words anywhere in a sentence. The team first demonstrated the design on translation tasks.

**Observed impact** Google used BERT, a Transformer model, to improve search. In one visa query, it could better distinguish a Brazilian travelling to the US from an American going to Brazil. By 2020, Google said BERT was involved in almost every English-language query. GPT-4 later used the architecture to generate text.

**Long-term outlook** As search systems synthesise answers, readers may find it easier to ask complex questions and harder to spot disagreements between sources. Access to original passages will shape both the attention authors receive and readers’ ability to catch errors.

**Evidence** · Paper and search example　[Original Transformer paper](https://arxiv.org/abs/1706.03762) · [Google · search example](https://blog.google/products/search/search-language-understanding-bert/) · [Google · BERT deployment](https://blog.google/products/search/search-on/) · [GPT-4 technical report](https://arxiv.org/pdf/2303.08774)

**Related questions** [Who makes an article accessible in another language?](#translation) · [Does a small company need to train its own model?](10-business.md#gpt-3)

[简体中文](../zh-CN/04-information.md#transformer) · [Chapter top](#information) · [Contents](../../README.md#questions)

---

[Previous · How does AI affect creative work and copyright?](03-creation.md)　|　[Next · How does AI affect trust in audio and video?](05-trust.md)
