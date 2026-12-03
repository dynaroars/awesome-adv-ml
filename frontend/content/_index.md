---
title: "Groups"
aliases: ["/groups/"]
---

This site tracks papers on **{{< v "what" >}}** at the main tracks of 22 top conferences in seven [CSRankings](https://csrankings.org/) fields, machine learning first: ML (ICML, ICLR, NeurIPS), NLP, computer security, AI, computer vision, software engineering and robotics. The **Areas** buttons at the top choose any mix of LLM, VLM, deep RL, text-to-image, physical-AI and federated-learning attacks, on every page.

{{% only "llm" %}}
**LLM attacks** (since 2019): jailbreaks, prompt injection and attacks on LLM agents, backdoors and poisoning, and privacy and extraction attacks, against text LLMs and LLM-based systems.
{{% /only %}}
{{% only "vlm" %}}
**VLM attacks** (since 2018): adversarial images and audio, visual jailbreaks, visual prompt injection and attacks on multimodal agents, backdoors and privacy attacks, against vision-language and other multimodal models.
{{% /only %}}
{{% only "drl" %}}
**Deep RL attacks** (since 2017): observation and state perturbations, adversarial policies and multi-agent attacks, reward and data poisoning, backdoors, action and environment attacks, and policy stealing, against deep reinforcement learning agents, and attacks on neural-network controllers.
{{% /only %}}
{{% only "t2i" %}}
**Text-to-image attacks** (since 2017): jailbreaks and unsafe-content attacks, attacks on concept erasure, backdoors and poisoning, membership inference and data extraction, adversarial and protective perturbations, and watermark and detector attacks, against text-to-image, diffusion and other image-generation models.
{{% /only %}}
{{% only "pai" %}}
**Physical-AI attacks** (since 2017): adversarial patches, objects and sensor attacks, jailbreaks and backdoors against vision-language-action models, embodied agents and robot policies; attacks on the camera, lidar and radar perception and the trajectory prediction of autonomous vehicles, drones and robots; and attacks on JEPA and other world models.
{{% /only %}}
{{% only "fl" %}}
**Federated-learning attacks** (since 2017): model poisoning and Byzantine attacks, backdoors, gradient inversion and data reconstruction, membership, property and label inference, and attacks on split and vertical learning, against federated, distributed and collaborative learning.
{{% /only %}}

Only attack papers count: new attacks, threat models and formal definitions, red-teaming methods and attack benchmarks. Defense-only papers are left out. The researchers who **define what an attack is** are listed on the {{< formal-links >}}.
