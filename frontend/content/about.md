---
title: "About"
toc: true
---

**Awesome Adv-ML** helps you find the papers, researchers and research groups working on **adversarial attacks on large language models (LLMs), vision-language and multimodal models (VLMs), deep reinforcement learning (DRL), text-to-image and other image-generation models (T2I), physical AI (PAI): robots, autonomous vehicles and world models, and federated and collaborative learning (FL)**, and in particular the people who **formalize attacks and define what an attack is**. It tracks attack papers at top conferences and organizes their authors into research groups. It is a fork of [Awesome NNV](https://awesome-nnv.roars.dev/), which does the same for neural-network verification.

The site has six **areas**: LLM, VLM, DRL, T2I, PAI (physical-AI) and FL (federated-learning) attacks. The **Areas** buttons at the top of every page show any mix of them; every list, score and chart is then computed from the chosen areas' papers only. Within an area, papers are grouped into [topics](../topics/).

## Venues

Conferences are grouped into seven fields, following [CSRankings](https://csrankings.org/). Machine learning comes first throughout the site:

| Field | Venues |
|:---|:---|
| ML, machine learning | ICML, ICLR, NeurIPS |
| NLP, natural language processing | ACL, EMNLP, NAACL |
| Sec, computer security | CCS, S&P, USENIX Security, NDSS |
| AI, artificial intelligence | AAAI, IJCAI |
| CV, computer vision | CVPR, ICCV, ECCV |
| SE, software engineering | FSE, ICSE, ASE, ISSTA |
| Rob, robotics | ICRA, IROS, RSS |

Coverage starts in 2019 for LLM attacks, the year of GPT-2 and the first universal adversarial triggers, in 2018 for VLM attacks, the year of the first attack on vision-language models at these venues, and in 2017 for the other areas: the year of the first adversarial examples against deep RL policies and of the first physical-world attacks on driving perception, and the start of attacks on generative image models and on federated learning. It includes accepted papers of upcoming conferences. Following CSRankings, only main-track papers of at least six pages count. Workshops, ACL Findings, companion volumes, demos, position papers, Datasets & Benchmarks tracks, keynotes and invited talks are left out. At AAAI and IJCAI only the main technical track counts, so the special tracks (such as AAAI's Safe, Robust and Responsible AI and AI Alignment tracks), which hold a number of attack papers, are not included.

Paper lists come from [dblp](https://dblp.org) (CC0) via its SPARQL service. For recent ICML, NeurIPS and ICLR years that dblp has not indexed yet, papers are read from the conference sites (`icml.cc`, `neurips.cc`, `iclr.cc`), and for the software-engineering conferences from `conf.researchr.org`, with authors matched by name until dblp catches up. dblp lacks IROS 2023 and 2026 and RSS 2025 and 2026: those papers come from OpenAlex's record of the IEEE proceedings and from `roboticsproceedings.org`.

## What counts as an attack paper

A paper counts when its **main contribution is an attack**: a new adversarial attack, a formal threat model or definition of an attack, a theory of why attacks succeed, a red-teaming method or attack benchmark, or a measurement study of attacks. Defense-only papers (safety alignment, guardrails, detectors, certified defenses, adversarial training, unlearning methods, watermarking schemes) are not counted. A paper that proposes both an attack and a defense counts when the attack is a main contribution.

### LLM attacks

Targets are generative LLMs (including code LLMs and reasoning models) and LLM-based systems (agents, retrieval-augmented generation, LLM-integrated applications). Attacks on multimodal LLMs belong to the VLM area, and attacks on LLM-controlled robots and other embodied agents to the PAI area. Attacks on image classifiers, CLIP-style encoders on their own and BERT-style classifiers are out of scope (text-to-image models have their own area), as are LLMs used to attack something that is not an LLM.

All four attack families count: jailbreaks, prompt injection and attacks on agents, backdoors and poisoning, and privacy and extraction attacks. Other adversarial manipulation of LLMs (hallucination induction, denial of service, attacks on watermarks and detectors) is filed under Other attacks.

### VLM attacks

Targets are vision-language and other multimodal models (image, video and audio language models) and multimodal agents (GUI, web and computer-use agents). Topics mirror the LLM ones: adversarial-input and black-box jailbreaks, visual prompt injection and multimodal agents, backdoors, privacy, red teaming and other attacks. Robots, embodied agents and autonomous vehicles belong to the PAI area, even when a VLM drives them.

### PAI attacks

Targets are **physical-AI models**: vision-language-action (VLA) models, embodied agents and other foundation-model or imitation-learned robot policies (diffusion policies and grasping models included); the learned **perception, prediction and planning models of autonomous vehicles, drones and robots** (camera, lidar and radar detection, lane detection, depth and flow estimation, tracking, localization, trajectory prediction, cooperative perception); and **world models**, including joint-embedding predictive architectures (JEPA). Topics are attacks on VLA models and robot policies, jailbreaks and red teaming of embodied agents, backdoors and poisoning, camera perception attacks, lidar, radar and sensor-fusion attacks, prediction, planning and localization attacks, and JEPA and world-model attacks. Learned controllers in a control loop (for example end-to-end steering models) are in the DRL area. Attacks on non-learned components (GPS spoofing of filter-based localization, lidar and radar signal spoofing that targets no learned model, scan-matching SLAM, classical planners and controllers, sensor firmware) and physical adversarial examples against detectors or classifiers outside an autonomous system (person detectors, face recognition, generic object trackers) are out of scope. No attack on a JEPA model itself has been found at the tracked venues so far, by title or among the works citing the JEPA papers; the world-model topic holds attacks on other learned world models.

### DRL attacks

Targets are agents trained by reinforcement learning and the policies they learn, single- and multi-agent, online and offline, and **neural-network controllers**: learning-enabled control systems in a closed loop (flight, locomotion, vehicle and end-to-end driving control), however they were trained. High-level robot policies (VLA models, diffusion and other imitation-learned manipulation policies) belong to the PAI area. Theoretical attacks on RL in Markov decision processes (for example provable reward poisoning) count; bandits on their own do not. Attacks on LLM agents or on the RLHF of LLMs belong to the LLM area, and RL used as a tool to attack something that is not an RL agent is out of scope.

Topics are attacks on observations and states, adversarial policies and multi-agent attacks, reward and data poisoning, backdoors, attacks on actions and dynamics, policy stealing and privacy attacks, and attacks on neural controllers. Robust-RL training, certified or verified RL, adversarial imitation learning (GAIL and the like) and regret bounds for adversarial MDPs are not attack papers.

### T2I attacks

Targets are text-to-image, text-to-video and other diffusion and image-generation models, including GANs and image-editing and personalization models. Topics are jailbreaks and unsafe-content attacks, attacks that recover erased or unlearned concepts, backdoors and poisoning, membership inference, data extraction and model or prompt stealing, adversarial perturbations against generation and editing (protective perturbations such as anti-mimicry cloaks included, since they are adversarial examples against a generator), and removal or forgery of watermarks and evasion of generated-image detectors. Diffusion models used to attack or defend image classifiers (adversarial purification), GAN training, and concept-erasure, watermarking and filtering methods on their own are not attack papers.

### FL attacks

Targets are the training protocols of **federated, distributed and collaborative learning**: horizontal and vertical federated learning, split learning and inference, decentralized and gossip learning, and Byzantine-robust distributed training. Topics are threat models and formal definitions, model poisoning and Byzantine attacks, backdoors and targeted poisoning, gradient inversion and data reconstruction, membership, property and label inference, and attacks on split and vertical learning. When the model trained or attacked in a federation is an LLM, a VLM, a text-to-image model, an RL agent or a physical-AI model, the paper belongs to that model's area; the FL area holds the attacks on the protocol for other models. Robust aggregation rules, secure aggregation and differential-privacy schemes on their own are not attack papers. Several classic papers of this area appeared at AISTATS, UAI and EuroS&P, which are not tracked.

### Labelling

A broad keyword filter scans every title. Each match is then reviewed with AI assistance, from its abstract where the conference site provides one and from its title otherwise, and recorded with a dated note in `topics.csv`. Every included paper has one area, one primary [topic](../topics/) and optional secondary tags. Labels are checked and corrected over time.

## Formalization

The site's first purpose is to find who defines attacks. A paper whose main contribution is a formal threat model, a definition, a taxonomy or a theory of attacks (why they work, provable limits, impossibility of defending) has its area's formal topic as primary topic (the {{< formal-links >}}). Any other paper that gives a formal definition, a threat model or a theoretical result for its attack is tagged `formal`. The leaders shown on those topic pages count both kinds of paper. Every author of such a paper is listed, even with a single attack paper, and the leaders rank first by papers whose primary topic is the formal one, then by all such papers, then by those written as last author, then by their citations.

## Researchers and groups

Every author with at least two attack papers (in the chosen areas) at the tracked venues is listed (and every author of a formal paper, see above), from students to senior faculty and industry researchers. Researchers are matched by their dblp ID, so namesakes are kept apart. Institutions come from dblp profiles and manual checks.

People are organized by **research group** rather than by university: a group is led by a researcher who is last author (usually the senior author) on at least two attack papers, and each other researcher joins the head who is last author on most of their papers, ignoring papers with ten or more authors. The heads of the larger groups (42 so far) have been checked against their own pages; memberships are not checked yet. Group names that have not been checked yet read "*name* group". All of a researcher's papers count toward their current group.

## Scores

Individual scores follow the CSRankings adjusted count: a paper with `N` authors gives `1 / N` credit to each listed author. A group's score is the geometric mean, over the seven fields, of `(sum of its members' adjusted counts in the field + 1)`, as CSRankings ranks institutions. In a group's paper count, a paper co-authored by several members counts once. The leaderboards open on the last 12 months and can be switched to the last five years or all years.

## Citations

Citation counts come from [OpenAlex](https://openalex.org/). Because OpenAlex often stores a preprint and its published version as separate entries, citations are summed across all records that match the paper's DOI or have the same title within a nearby year. Citations are shown for reference and do not affect rankings.
