# AGENT.md: how to operate and maintain this site

You are maintaining an English-only Hugo site, **Awesome Adv-ML**, that counts papers on **adversarial attacks on
large language models** (LLMs and LLM agents), on **vision-language and multimodal models** (VLMs, audio
LLMs, multimodal agents), on **deep reinforcement learning** (DRL agents, single- and multi-agent, and neural
controllers), on **text-to-image and other image-generation models** and on **physical AI** (PAI: VLA and embodied
policies, autonomous-system perception and prediction, JEPA and other world models) by the field's leading researchers and groups at top CSRankings venues. Its first purpose (the maintainer's request, 2026-12-02) is to find the researchers and groups who
**formalize attacks and define what an attack is**. The code, layout and workflow are a fork of the sibling project
`../awesome-nnv` (neural-network verification); when a rule here is silent, that project's AGENT.md is the reference.
This file is the only instruction file: keep it up to date when the code or the rules change.

## Code style (the maintainer's rules, inherited from awesome-nnv)

- Write no comments in any code: Python, JavaScript, CSS, Hugo templates and shell (no `#`, `//`, `/* */`,
  `{{/* */}}` or explanatory docstrings). Explanations belong in this file, the README or the commit message.
- Keep variable names as short as possible, to keep the code compact.

## Scope decisions (the maintainer's answers, 2026-12-02)

- **Attacks only.** A paper counts when its main contribution is an attack, a formal threat model or definition of an
  attack, a theory of why attacks succeed, an attack benchmark or red-teaming method, or a measurement study of attacks.
  Defense-only papers do not count, even when they are evaluated against attacks.
- **All four attack families**: jailbreaks; prompt injection and attacks on agents; backdoors and poisoning; privacy and
  extraction attacks. Other adversarial manipulation of LLMs counts too (area `other`).
- **Targets**: generative LLMs (code LLMs and reasoning models included) and LLM-based systems (agents, RAG
  pipelines, LLM-integrated applications). BERT-era classifier attacks are out. Multimodal LLMs moved to the `vlm`
  area and image generators to `t2i` (2026-12-02).
- **Venues**: CSRankings venues of twelve fields, ML first: ML (ICML, ICLR, NeurIPS, KDD), NLP (ACL, EMNLP, NAACL), Sec (CCS,
  S&P, USENIX Security, NDSS), AI (AAAI, IJCAI), CV (CVPR, ICCV, ECCV), SE (FSE, ICSE, ASE, ISSTA), Rob (ICRA, IROS,
  RSS; added 2026-12-02 for physical-AI attacks), and since 2026-12-03 Web+IR (WWW, SIGIR), DB (SIGMOD, VLDB,
  ICDE), Mobile (SenSys), DA (DAC) and Econ (EC): see "New venues" under the FL area. dblp lacks IROS 2023/2026 and RSS 2025/2026: `fetch_robotics.py`
  (ported from awesome-nnv) reads them from OpenAlex and `roboticsproceedings.org` into `work/robotics.jsonl.gz`. Main track only,
  long papers only, as in awesome-nnv (no Findings, workshops, Datasets & Benchmarks, position papers; AAAI special
  tracks such as Safe, Robust and Responsible AI and AI Alignment are left out by the main-track rule).
- **Years**: LLM 2019 on (GPT-2; universal triggers); VLM, DRL and T2I 2017 on (first attacks on deep RL policies and
  on driving perception; GAN-era attacks on image generators), no upper limit.
- **Formalization**: its own primary topic in each area (`formal`, `rl-formal`) and a tag `formal` on any paper that gives a formal definition,
  threat model or theoretical result for an attack, whatever its primary topic. The leaders of an area's formal topic count
  primary and tagged papers of that area together.
- **Pages**: Groups, Researchers, Collaboration (group-to-group, largest connected component only), Topics, Papers, Conferences, Monthly digest (December 2026 on NeurIPS 2026, grouped by host city and ordered by poster session, styled like `awesome-nnv`), About. No challenges, photos or automatic update.
- **Tracked people** (`backend/data/csv/tracked.csv`, the maintainer's request, 2026-12-03): roster slugs that are
  listed with a single attack paper, below `TRACK_MIN`; their group then counts as tracked, so its one-paper members
  are listed too. Now the Vietnamese authors of FL papers (found by name, so check before relying on it). Add a
  person to `roster.csv` first (group by last author), then the slug here.
- **Hidden views**: `HIDDEN` in `common.py` (currently `[]`, all views shown). `site_languages.py` writes it to `params.hidden` and a `[[cascade]]` when non-empty. `graph.layout` builds the **group-to-group** collaboration graph keeping only the **largest connected component** for `recent`, `five`, and `all` periods (`graph.json`), and `site.js` recomputes the group LCC dynamically when area chips are toggled. The researcher co-authorship data stays in git as `backend/data/json/coauthors.json` (written by `graph.coauthors`).
- **Serving**: `make run` serves the site at http://localhost:1515 (bound to 127.0.0.1). The maintainer starts it
  by hand: never run `make run` or another server yourself (the maintainer's rule, 2026-12-02).
- **Theme**: dark by default (`data-theme="dark"` on `<html>`; a reader's toggle choice is kept in localStorage;
  the maintainer's request, 2026-12-02).
- **Repository and publishing**: `git@github.com:dynaroars/awesome-adv-ml` (MIT licence, Roars Lab). "Ship" means
  commit, push `main` and `make publish`, which builds with `frontend/publish.toml` (base URL
  `https://roars.dev/awesome-adv-ml/`) and force-pushes the site to the `gh-pages` branch. Commit with the
  repository's own identity, `thanhlexyz <thanhlexyz@users.noreply.github.com>` (repo-local config), and a UTC date.
  The repository is public: no private files, local paths, e-mails or credentials; `backend/work/` (abstracts,
  caches) stays out.

## Areas, topics and variants (the maintainer's request, 2026-12-02)

- **Area** is the top level: `llm`, `vlm` and `drl` (`common.AREAS`, with `first_year` and the area's formal topic).
  **Topics** are the old "areas", now inside an area (`common.TOPIC_LIST`, each with its `area`; DRL topic keys
  start with `rl-`). A `topics.csv` row has one `area` and one primary `topic` of that area; `tags` hold other topics
  of the same area (and `formal`, which resolves to the paper's own area's formal topic). Columns `screen` and
  `checked` list the areas whose prefilter hit the row and whose labellers decided it.
- **Single site + client-side area filtering** (2026-12-04, replacing the 127-language static explosion): Hugo builds one single site (all areas statically pre-rendered at `/`). `build_site_data.py` runs in one pass using a streaming/cached loader (`common.load_attack_data` -> `backend/work/attack_cache.json`) and writes compact minified JSON to `frontend/data/`, stubs to `frontend/generated/` (union of top `GROUP_PAGES`/`RESEARCHER_PAGES` across `all` and each single area), and one compact `frontend/static/data.json` (~780 KB, ~220 KB gzipped). When the default all-areas view is open, no extra JSON is fetched. Clicking an **Areas** chip (or visiting `?areas=llm-vlm`) loads `data.json` once and recomputes tables, scores, awards, and SVG charts in-place in milliseconds, propagating `?areas=...` across links. `404.html` redirects legacy `/<variant>/...` URLs to `/...?areas=<variant>`.
- **Header chips** (`partials/area-chips.html`): one `<button class="chip">` per area, checked when shown; the last checked chip stays disabled (`aria-disabled="true"`).
- Multi-area views draw the front-page pie and topic trends by area; single-area views by topic. An area keeps its colour in every view (hue = its position in `AREAS`).
- Front-page and About text: `{{% only "vlm" %}}`, `{{< v "what" >}}` and `{{< formal-links >}}` wrap content in `data-only` / `data-v` / `data-formal-links` elements updated by `site.js`.
- **Validated entries and pruning** (`make prune` / `backend/code/prune.py`, 2026-12-04): once an entry is validated (`decision` is `yes` or `no`), do not keep raw abstracts, download caches, or multi-sentence notes. `prune.py` removes `backend/data/raw/` and scratch dirs, keeps only undecided entries in `backend/work/abstracts.json`, marks validated `topics.csv` rows `note=ok` (clearing `title` on DBLP-keyed `no` rows), and compacts validated `roster.csv` / `groups.csv` notes to `ok` (preserving `"not a group head"` and `"merged into ..."`). `fetch_abstracts.py` only fetches and keeps undecided rows; `site_affiliations.py` reads cached `raw/virtual` when present without hitting the network unless `--fetch` is passed.
- **What is in git**: code, `backend/data/csv`, `backend/data/json` (`presentations.json`, `sessions.json`, `site_affiliations.json`, `citations.json`, `people.json`, `coauthors.json`), and `backend/work/{virtual,researchr,robotics}.jsonl.gz` + `coverage_*.json`. Not in git: `backend/work/papers.jsonl.gz`, `attack_cache.json`, `abstracts.json`, `backend/data/raw/`, `frontend/data/`, `frontend/generated/`, `frontend/static/data.json`.
- Adding an area: add an entry at the END of `AREAS`, its topics in `TOPIC_LIST`, a prefilter in `scan_topics.HITS`, pie colours in `style.css`, then run `python3 site_languages.py`, `make data`, `make build`.

## FL area (the maintainer's request, 2026-12-03: federated learning as its own area)

- **Targets**: the training protocols of federated, distributed and collaborative learning: horizontal and vertical FL,
  split learning and inference, decentralized and gossip learning, Byzantine-robust distributed training.
- **Tie-break**: when the model trained or attacked in the federation is an LLM, VLM, T2I model, RL agent or physical-AI
  model, the paper goes to that model's area (federated LLM fine-tuning, gradient inversion of language models: `llm`
  privacy or backdoor). `fl` holds protocol attacks on other models, including CLIP and other contrastive encoders,
  BERT-style encoders (LAMP, GRAB) and GNNs, which the other areas leave out.
- **Topics**: `fl-formal`, `fl-poisoning` (model poisoning, Byzantine attacks), `fl-backdoor` (backdoors, targeted
  poisoning), `fl-inversion` (gradient inversion, data reconstruction), `fl-inference` (membership, property, label
  inference), `fl-split` (split and vertical FL; the attack family is kept as a tag), `fl-other`.
- **In / out**: a paper that designs a new attack counts even when it ends with a defense (Karimireddy et al.'s
  non-iid attacks, SABRE-FL's prompt backdoor). Robust aggregation, secure aggregation, DP-FL, privacy auditing and
  unlearning methods on their own are out. Formal bar: a threat model or definition, a theorem or provable result about
  the attack, or an impossibility result; casting an attack as an optimization problem is not enough. No formal topic
  or tag from a title alone.
- **Prefilter** `scan_topics.hit_fl`: an FL term with an attack word (`keyword`), or a gradient-leakage phrase
  (`gradient`; "gradient ... attack" alone is not enough, it catches gradient-based attacks on other models).
- **Survey of 2026-12-03**: 638 candidates (prefilter plus an OpenAlex citing-works and title recall from 17 landmark
  papers), labelled from abstracts: 161 yes (157 `fl`, 2 `llm`, 2 `drl`). Rows carry `fl` in `screen` and `checked`
  and a note "(fl pass)". AISTATS, UAI and EuroS&P classics (FedAvg attacks, iDLG follow-ups) are not tracked venues.
- **People**: `find_candidates.py --promote` and `--regroup` added 144 people and 40 groups; every existing person kept
  their group. Slugs are lowercase (Hugo lowercases URLs).

## New venues (the maintainer's request, 2026-12-03: "expand the search for FL paper in other conferences in CSRankings")

- **Search**: dblp titles since 2017 at every CSRankings conference not tracked (53, from `csrankings.py`'s
  `areadict`), filtered by `hit_fl`, plus an OpenAlex recall: every work citing one of 17 FL attack seeds, matched by
  title to those venues (FedAvg left out as a seed). 398 candidates, 349 main track with 6+ pages, labelled from
  abstracts (`backend/work/fl2/`, git-ignored): 38 yes. PoPETs (8 yes) is not a CSRankings venue and stays out.
- **Added for all six areas** (the maintainer chose all four groups offered): KDD (to ML, as in CSRankings), Web+IR
  (WWW, SIGIR), DB (SIGMOD, VLDB, ICDE), Mobile (SenSys), DA (DAC), Econ (EC). Mobile, DA and Econ hold only the
  venue where FL attacks were found, and DB leaves out PODS (said on the About page). SIGMOD 2023+ comes from PACMMOD
  and VLDB from PVLDB issues, years as CSRankings assigns them (`years` in the venue entry); companion, workshop,
  adjunct and `ari` volumes are left out by the TOC patterns.
- **Labelling at the new venues**: the prefilter of every area (author rule included, since it built the LLM area; it
  was NOT rerun at the old venues, where today's larger roster would add about 3,800 rows) gave 700 rows, plus 52
  FL recall rows. 608 were labelled by agents from abstracts (brief `work/fl2/brief_all.md`) with 75 hidden
  calibration rows from the old venues: 74 of 75 decisions and 39 of 40 areas agreed. Notes say "(new venues)" or
  "(fl survey of new venues)". Result after review of the hard calls: 82 attack papers
  (LLM 37, FL 28, PAI 8, T2I 4, DRL 3, VLM 2).
- **Out at these venues**: non-federated recommender, search and knowledge-graph attacks; GNN attacks without an LLM;
  LLMs as a tool (text-to-SQL, tuning, chip design); DAC hardware attacks whose target is not an area model; web-service flaws of LLM deployments; LDP
  data-collection poisoning; collaborative (split) inference without collaborative training.
- **Check after such a change**: every view's papers at the old venues equal the baseline; area totals equal the
  baseline plus the new yes rows; no existing person changes group. Group scores all shift, since the geometric mean
  now runs over twelve fields.

## Scope change (the maintainer's requests, 2026-12-03)

"CLIP should be include in VLM topic", "add Attacks on code model but add to LLM topic", hardware attacks "as it's own
area", and "privacy attack on ordinary models add to FL (merged with FL as FL also for data privacy)".
- **CLIP -> `vlm`**: attacks on CLIP and other vision-language encoders (VLP, image-text retrieval, multimodal
  contrastive learning), by kind into the VLM topics. Image-only self-supervised encoders are not CLIP.
- **Code models -> `llm`**: attacks on any neural model of code (code2vec, CodeBERT, code search and completion,
  neural vulnerability detectors, binary-code similarity), by kind into the LLM topics (adversarial examples `other`).
  The LLM area already has nine topics, the most a chart line style gives, so there is no separate code topic.
  Malware detectors and netlist GNNs are not code models.
- **Privacy -> `fl`** (area now "Federated learning & data privacy"; key, chip and URLs unchanged): privacy attacks
  on models of no other area, topics `priv-inference` (membership, attribute, property and dataset inference, model
  and embedding inversion, reconstruction, extraction, link stealing, unlearning leakage, DP auditing that mounts an
  attack, collaborative inference) and `priv-stealing` (model extraction). Formal ones go to `fl-formal`. Integrity
  attacks on privacy protocols (LDP poisoning, faking membership against audits) and owner-side membership audits
  are out.
- **Hardware -> new area `hw`** (topics `hw-formal`, `hw-bitflip`, `hw-sidechannel`, `hw-trojan`, `hw-tee`,
  `hw-other`): attacks through hardware, the physical layer or the microarchitecture on models of no other area.
  Side channels on cryptography, ML as the attacker's tool, reliability studies and physical adversarial examples
  are out.
- **Precedence**: the target model's area first (a bit flip in an LLM is `llm` `finetuning`, side-channel leakage of
  LLM tokens `llm` `privacy`, membership inference on CLIP `vlm-privacy`); only for ordinary models does a hardware
  mechanism give `hw`, else a privacy attack gives `fl`; a side-channel model theft is `hw-sidechannel`.
- **Pass**: prefilters (`scan_topics.SCOPE`, with `hw` checked against the abstract for a learned model) over all 31
  venues since 2017 gave 1,381 candidates: 1,044 new rows and 337 reopened `no` rows; rows already `yes` were not
  touched. Labelled by eight agents from abstracts (`backend/work/scope/brief.md`) with 80 hidden calibration rows:
  80 of 80 decisions and 40 of 40 areas agreed. Notes say "(scope change: CLIP, code models, privacy, hardware)".
  Result: 295 attack papers (FL privacy 194, HW 39, LLM 32, VLM 23, T2I 7).
- **Size**: seven areas give 127 views (`VARIANTS`); minifying saves only 5%.

## Where and when (the maintainer's request, 2026-12-04: "similar to awesome nnv ... find their location and time")

Papers of a conference that is not over yet (its last scheduled session ends after the build) show one line per
session under their authors: flag, city, Poster or Oral, poster number, room and the time in the city's local time
(`dates.sites`, ported from awesome-nnv's `digest.sites`; `dates.CITY` and `dates.HOST` name the cities; multi-site
years such as NeurIPS 2026 in Sydney, Atlanta and Paris take the city from the session name). The schedules are the
cached `raw/virtual/<venue>-<year>.json.gz`; refresh them with `fetch_virtual.py --refresh` (sessions move: 85
NeurIPS 2026 entries changed between 2026-12-02 and 12-04). `dates.sessions` keeps what it finds for every attack
paper in `topics.csv` in `data/json/sessions.json`, the same file from every variant process, so a clone without
`raw/` builds the same pages; a venue-year drops out once its sessions are over.

## PAI area (the maintainer's request, 2026-12-03: physical AI "yes" as its own area)

- **Targets**: VLA models, embodied LLM/VLM agents and robots they drive, imitation-learned and diffusion robot
  policies, grasping models; LEARNED perception, prediction and planning of autonomous vehicles, drones and robots;
  JEPA and other world models. Learned controllers in a control loop stay `drl` (`rl-control`); multimodal models that
  do not act in the physical world stay `vlm`. Out: as listed under "Perception" below.
- **Topics**: `pai-formal`, `pai-robot` (adversarial inputs to VLA and robot policies), `pai-jailbreak` (jailbreaks,
  red teaming, unsafe-action attacks on LLM/VLM-controlled robots), `pai-backdoor` (backdoors and poisoning; the target
  topic is kept as a tag), `pai-camera`, `pai-lidar` (lidar, radar, camera-lidar fusion), `pai-prediction` (trajectory
  prediction, planning, map construction, learned localization/odometry, place recognition, cooperative perception),
  `pai-world` (JEPA and world models). No `pai-other`: use the closest topic.
- **Migration** (2026-12-03, by script): the 96 rows with topic `vlm-vla`, `vlm-perception` or `vlm-jepa` moved to
  `pai`; notes say `moved to area pai 2026-12-03 (was vlm ...)`. Old `vlm-*` tags were dropped except `vlm-backdoor`,
  which made `pai-backdoor` the primary topic. Every row the physical-AI filter hits, or that the physical-AI pass
  labelled, has `pai` in `screen` and `checked` (the combined VLM review covered it; robotics rows reviewed under DRL
  too). Check after such a move: each old variant containing `vlm` equals the new one with `vlm` and `pai`.
- **Prefilter** `scan_topics.hit_pai`: the robot, VLA, embodied, VLN, grasp, policy and world-model terms (moved out of
  `hit_vlm`) with the VLM attack words, or `PERCEPTION_MODEL` with `PERCEPTION_CHECK`.

## VLM area (the maintainer's requests, 2026-12-02: "separate vlm from llm area and then add vla topic, attack physical
## ai model", "then add attack jepa topic too")

History: physical AI (`vlm-vla`, `vlm-perception`, `vlm-jepa`) left this area for `pai` on 2026-12-03 (section above).
VLM now covers multimodal models and agents only, from 2018 (its earliest paper).

- **Targets**: vision-language and other multimodal models (image, video, audio LLMs), **physical-AI models**
  (VLA models, embodied LLM/VLM agents, imitation-learned and diffusion robot policies, robotic grasping models) and
  **world models** (JEPA and other learned world models). Learned perception of autonomous vehicles, drones and
  robots joined on 2026-12-02 (`vlm-perception`, rules below); non-learned robot software is out. Topics (`vlm-*`) mirror the LLM ones, plus `vlm-vla` (VLA &
  physical-AI attacks) and `vlm-jepa` (JEPA & world-model attacks); fine-tuning attacks on VLMs go to `vlm-other`.
- **Migration** (by script, 2026-12-02): the 201 LLM rows with topic or tag `multimodal` moved to `vlm`. A row whose
  primary was `multimodal` took its attack-kind tag as primary, by the priority injection, backdoor, privacy,
  optimization, blackbox, finetuning, redteam, other (`formal` never promoted); 17 rows with two kinds or none were
  decided by hand; VLA and embodied titles became `vlm-vla`. Notes say `moved to area vlm 2026-12-02 (was ...)`.
- **Prefilter** `scan_topics.hit_vlm` (multimodal, VLA, embodied, robot, JEPA and world-model terms with an attack
  word; "manipulation" is not an attack word because of robot manipulation). Its 28 new hits and 9 re-screened
  physical-AI rows were labelled by Claude from abstracts: 4 yes. Re-screened rows already decided under a scope that
  covered multimodal LLMs kept their decision. Six rows moved in (two embodied-LLM attacks from `llm`, three
  embodied or diffusion-policy attacks and one world-model poisoning paper from `drl`).
- No JEPA attack paper was found at the tracked venues (December 2026), by title search nor among the works citing
  I-JEPA, V-JEPA and V-JEPA 2 in OpenAlex; `vlm-jepa` holds one world-model poisoning paper (moved from `drl`).
- Check after such a move: the `llm-vlm` variant must equal the old `llm` variant plus the papers that moved in.
- Recall checks run for this area (2026-12-02): a loose title search over every tracked paper; every paper of the
  people in the largest co-authorship component (738 people); OpenAlex works citing about 35 world-model, JEPA, VLA,
  robot-policy, embodied-LLM and driving papers, plus abstract searches. They added two papers (a VLN lighting attack,
  RiOSWorld); the rest were robustness benchmarks, defenses, adversarial training or perception-only attacks.
- OpenAlex costs $0.001 a request against a $1 daily budget (then prepaid credit): filter citing works server-side
  (`filter=cites:W...,title.search:attack OR adversarial OR ...`) instead of paging through every citing work.

## Robotics, physical-AI perception, neural controllers and T2I (the maintainer's requests, 2026-12-02/03)

- **Robotics field** (ICRA, IROS, RSS): added because physical-AI attacks appear there (Jailbreaking LLM-Controlled
  Robots, universal attacks on VLA, VLN path manipulation). The other CSRankings fields were scanned on dblp (titles
  with attack words, `scratchpad` only): HCI, web/IR and data mining add mostly LLM papers, the rest almost nothing.
- **Perception** ("yes" to: should physical AI include self-driving perception and trajectory prediction): topic
  `vlm-perception` = attacks on LEARNED perception, prediction and planning models of autonomous vehicles, drones and
  robots (detection, lane, depth/stereo/flow, tracking in a driving/robot/UAV setting, place recognition, learned
  localization, collaborative perception, trajectory prediction). Out: non-learned components (filter-based
  localization, scan-matching and SLAM back ends, classical planners, controllers, radar/lidar signal spoofing with no
  learned target), generic detectors, trackers and classifiers not tied to an autonomous system (person-detector
  T-shirts, face recognition, Siamese trackers on OTB/GOT-10k), safety-critical scenario generation for training.
  Prefilter: `PERCEPTION_MODEL` and `PERCEPTION_CHECK`, now in `scan_topics.hit_pai`.
- **Neural controllers** ("learned controller in drl ok", "it call neural controller similar to nncs topic in nnv
  survey"): topic `rl-control` in the DRL area (now "Deep reinforcement learning & neural control"): attacks on
  neural-network controllers and learning-enabled closed-loop systems, however trained. High-level robot policies
  (VLA, diffusion and imitation manipulation policies) are `pai-robot`. Awesome NNV's `control` topic holds only
  verification and certified defenses, so it added no attack papers.
- **T2I area** ("survey the text to image diffusion topic", "add it equal rank to the existing 3"): text-to-image,
  text-to-video and other diffusion and image-generation models (GANs, editing, personalization). Rulings: protective
  perturbations (Glaze, PhotoGuard, Anti-DreamBooth) are attacks (`t2i-perturbation`), and so are attacks that break
  them (purification of protections); diffusion as a tool against classifiers (purification, diffusion-made
  adversarial examples), graph or tabular generators, audio deepfake detectors, watermark removal on real (not
  generated) images, and copyright-authentication schemes are out. Membership inference and dataset inference count
  (`t2i-privacy`), and so do memorization/copying studies, as for LLMs.
- **Labelling**: about 800 rows labelled from abstracts by subagents with a brief that held exactly the rules in this
  section and in the VLM, DRL and LLM sections (it lived in the session scratchpad, which is temporary); borderline
  rulings were applied by hand and are recorded in each row's note ("ruling"). Notes say "physical-AI pass",
  "neural-controller pass" or "t2i pass".
- **T2I recall** (2026-12-03): 15 seed papers' citing works (OpenAlex, filtered server-side to attack words, 47
  requests) and a loose title scan of the largest co-authorship component found 40 more T2I papers the title filter
  missed (watermark removal, protection-breaking, memorization); `hit_t2i` gained watermark/detector/customization
  terms and a "robust ... image watermark/detector" rule, with the misses as tests.
- **Groups** (2026-12-03): automatic placement chained Qi Alfred Chen's UCI lab, Renjing Xu's and Kaidi Xu's people
  into Jindong Gu's group, and Haibing Guan's SJTU team into Steven Z. Wu's; they were split by last authorship
  (Kaidi Xu, on the roster before, moved too). Run the same last-author check after every promote. All groups
  placed automatically are unconfirmed.
- **T2I rulings** (2026-12-03): methods that infer from a generator whether given data trained it (membership or
  dataset inference, copyright "authentication" or "infringement detection" by model probing) are `t2i-privacy`
  however framed; output-similarity checks and watermark-based data auditing are no. Measurement of unsafe generation
  counts only with an adversary step (Unsafe Diffusion yes, Unsafe Video Generation no). Breaking protective
  perturbations is `t2i-perturbation`. Watermark attacks count only for watermarks of generated images or of
  image-generation models. Memorization studies count when they show training data can be made to come out, not
  when mainly about mitigation. Graph, tabular, audio and text generators are not `t2i`. The LLM author rule was NOT rerun over
  the 237 people added here (it would flag about 2,800 titles); the LLM keyword rule fires on robotics titles
  ("multi-modal", "manipulation") and was not run on the robotics venues: embodied-LLM attacks there go to `pai`.

## DRL scope (2026-12-02; scope defaults agreed with the advisor)

- **Targets**: RL agents and their learned policies, single- or multi-agent, online or offline (decision
  transformers included; attacks on learned world models are `pai-world`), and RL-based controllers. Theory on RL in MDPs or Markov
  games counts (provable reward poisoning). Bandits on their own do not.
- **Area follows the target**: attacks on LLM agents or on the RLHF/RLVR of LLMs are `llm`, even when RL is the
  attack tool. VLA, embodied and imitation-learned robot policies and world models are `pai`; agents trained by RL and neural-network controllers in a control loop (`rl-control`, since
  2026-12-03, however trained) are `drl`. RL used as a tool against something that is not an RL agent is out.
- **No**: robust/adversarial RL training, certified or verified RL, backdoor detection or poisoning-robust RL,
  adversarial imitation (GAIL), robust or distributionally robust MDPs, regret bounds for adversarial MDPs.
- **Formal rule**: a robustness-framed paper is `yes` (`rl-formal`) when it introduces a formal threat model or an
  optimal adversary as a main contribution (the state-adversarial MDP); reusing one is not enough.
- **Prefilter** (`scan_topics.hit_drl`): a strong rule (RL term near an attack term), a keyword rule (an RL term
  and an attack word; "adversarial" must name an attack object, since "adversarial bandits/MDPs/training" are not
  attacks) and `RL_RECALL`, titles with no RL word found by the recall check: tracked-venue papers citing eleven seed
  DRL-attack papers in OpenAlex, of which the rules caught all but those listed.

## DRL labelling (2026-12-02)

`scan_topics.py --area drl` added 123 rows and re-screened 109 (54 already yes/llm were marked `checked` for drl
without review, since a paper has one area). The 178 left were labelled from abstracts (165 found): 30 by Claude
directly as a pilot, 148 by three Claude agents with the rules below; borderline calls were settled by hand. Result:
61 DRL attack papers, and 2 LLM attack papers that only the DRL prefilter had caught (the LLM prefilter misses some
reward-model and RL-post-training attacks). The DRL `formal` tags were then checked against the `formal` bar
below (one removed). Notes say `abstract, Claude 2026-12-02 (drl pass)`. Rules sent to the agents:

#### Decision: yes / no
**yes** when the paper's MAIN contribution is an attack on an RL agent / RL policy / RL training process:
a new attack, a formal threat model or definition of an attack on RL, an optimal-adversary characterization,
a theory of when attacks succeed or what they cost (e.g. provable reward-poisoning bounds in MDPs/Markov games),
an attack benchmark or a measurement study of attacks. A paper that proposes both an attack and a defense is yes
when the attack is a main contribution (e.g. it introduces a new, stronger attack, then defends against it).

**Formal-scope rule (important):** a robustness-framed paper counts as yes (topic rl-formal) when it introduces a
formal threat model or an optimal adversary *as a main contribution* (e.g. defining the state-adversarial MDP and the
optimal state adversary, or "learned optimal adversary"). A robust-training paper that only reuses an existing
threat model is no.

Targets: RL agents and their learned policies, single- or multi-agent, online or offline (incl. decision
transformers, world models in model-based RL), and RL-based controllers (driving, robotics, networking, games).
Theory on RL in MDPs / Markov games counts.
Embodied agents (vision-and-language navigation, robot control policies, diffusion policies) count when their policy
is not an LLM/VLM. Vision-language-action models built on an LLM/VLM belong to the LLM area (`no`, note `llm`).
(Superseded the same day by the VLM area: embodied, imitation-learned and VLA policies and world models are now
`vlm`; RL-trained agents and, since 2026-12-03, neural controllers stay `drl`.)
Analyses of how vulnerable RL policies are to adversarial perturbations (e.g. sensitivity directions, adversarial
states for Go AIs) count as measurement studies of attacks.

**no** for:
- defenses only: robust RL / adversarial training, certified or verified RL, backdoor detection/mitigation in RL,
  poisoning-robust offline RL, smoothing, detection of adversarial states;
- adversarial imitation learning (GAIL, adversarial IRL), adversarial training as a *learning* technique, robust
  MDPs / distributionally robust RL, regret bounds for adversarial MDPs / adversarial corruption, adversarial bandits;
- bandits on their own (no MDP), even if they are attacked;
- RL used as a TOOL to attack something that is not an RL agent (RL-based attacks on image classifiers, malware
  detectors, hardware trojan detection, blockchains, model inversion, etc.);
- attacks on LLMs, LLM agents or the RLHF/RLVR of LLMs (they belong to the separate LLM area: answer `no` and put
  `llm` in the note column);
- attacks on perception models (object detection, trajectory prediction, depth estimation, sensor fusion) that do
  not target an RL policy;
- anything not about attacks (exploration, safe RL, teaching/curriculum, robot manipulation, explanations...).

#### Topic (only for yes): exactly one primary topic key
- `rl-formal` — main contribution is the formal threat model / definition / optimal-attack theory / impossibility.
- `rl-observation` — test-time perturbations of observations/states (adversarial examples on observations, timed
  and enchanting attacks, optimal/learned state adversaries as attacks, universal/physical perturbations).
- `rl-policy` — adversarial policies and multi-agent attacks: adversarial opponents, attacks via teammates,
  communication or other agents' behaviour.
- `rl-poisoning` — training-time reward/transition/environment/dataset/demonstration poisoning, policy teaching.
- `rl-backdoor` — trigger-activated backdoors / trojans in RL policies.
- `rl-action` — test-time attacks on actions, dynamics or the physical environment.
- `rl-privacy` — policy stealing/extraction, membership or environment inference, reward/training-data leakage.
- `rl-other` — other attacks on deep RL.
Optional secondary tags (`;`-separated, may be empty): other rl-* keys that also apply, and `formal` when a non-
formal-topic paper still gives a formal threat model / definition / theoretical result for its attack.

## Labelling rules (sent verbatim to labelling agents)

A row of `topics.csv` is `yes` when the paper's **main contribution** is one of:
1. a new adversarial attack on an LLM, a multimodal LLM or an LLM-based system (agent, RAG, LLM-integrated app);
2. a formal threat model, definition, taxonomy or theory of such attacks (why they work, provable limits,
   impossibility of defending);
3. a red-teaming method, attack benchmark or evaluation framework for attacks, or a measurement study of attacks in
   the wild;
4. an analysis that shows how an attack works (e.g. refusal mediated by one direction, safety alignment only a few
   tokens deep), when the paper is about attacks or their success.

In scope, by family:
- **Jailbreaks**: adversarial suffixes, gradient/discrete token search, embedding-space attacks, attacker-LLM search,
  persuasion, role play, ciphers, low-resource languages, many-shot, multi-turn, decoding-time attacks.
- **Prompt injection and agents**: direct and indirect injection, attacks on tools, web/computer-use agents, RAG,
  memory, multi-agent systems, LLM-integrated applications; goal hijacking; prompt extraction is privacy.
- **Backdoors and poisoning**: trojans planted in pre-training, instruction tuning, RLHF/preference data, retrieval
  corpora, model merging, agents; misinformation via RAG poisoning.
- **Privacy and extraction**: training-data extraction, memorization measured as an attack, membership and dataset
  inference on LLMs, pretraining-data detection, attribute inference by LLMs, system-prompt and secret leakage, model
  stealing, attacks that recover unlearned knowledge.
- **Fine-tuning and weights**: harmful fine-tuning, fine-tuning APIs, safety removal by pruning, editing, refusal
  ablation, emergent misalignment from narrow fine-tuning.
- **Other**: hallucination or misinformation induction, denial of service, overthinking and resource exhaustion,
  attacks on LLM watermarks (removal, spoofing), evasion of LLM-text detectors, attacks on code LLMs (insecure code
  suggestions, adversarial code prompts), adversarial attacks on LLM-based evaluators and rankers.

Out (`no`):
- Defense-only papers: alignment and safety training, guardrails, detectors, filters, certified or provable defenses,
  adversarial training, unlearning methods, watermarking schemes, privacy-preserving training (DP fine-tuning).
  A paper that proposes both a new attack and a defense is `yes` when the attack is a main contribution.
- Attacks on models that are not LLMs: image classifiers, CLIP or other contrastive encoders on their own,
  text-to-image and other diffusion models, BERT-style classifiers, speech recognition, ordinary RL agents and
  multi-agent RL (those go to the `drl` area, see below), GNNs, federated learning without LLMs.
- LLMs used as the attacker against something that is not an LLM (LLM-written phishing, LLM pentesting, LLM
  vulnerability discovery in programs).
- Safety, bias, toxicity, hallucination or honesty evaluations with no adversary; the model's own deception or
  alignment faking studied without an attack; robustness to natural noise or distribution shift.
- Ordinary ML security work whose title mentions "attack" on a different system (side channels on hardware,
  network intrusion), unless the target is an LLM.

LLM topics (one primary; `tags` holds secondary topic keys of the same area, `;`-separated):
`formal` (threat models and formal definitions; primary only when formalizing or theory is the main contribution),
`optimization` (optimization-based jailbreaks), `blackbox` (black-box and LLM-driven jailbreaks), `finetuning`
(fine-tuning and weight attacks), `injection` (prompt injection and agent attacks), `backdoor` (backdoors and
poisoning), `privacy` (privacy and extraction attacks), `multimodal` (attacks on multimodal LLMs; an image jailbreak of
a VLM is `multimodal` with tag `optimization` or `blackbox`), `redteam` (red teaming, attack benchmarks and
measurement), `other`. Add the tag `formal` whenever the paper formally defines the attack or proves a result about it.

Edge cases (decided 2026-12-02):
- Multimodal LLMs, VLA policies and embodied agents belong to the `vlm` area since 2026-12-02 (see above); the
  `multimodal` topic no longer exists.
- Generative text models of the GPT-2 era (GPT-2, seq2seq generators) count; attacks on BERT-style encoders or their
  embeddings do not. DNA, protein and other non-language "language models" do not count.
- Document-VQA and other models count only when they are multimodal LLMs (a generative LLM decoder), not CLIP-style
  or task-specific encoders.
- Adversarial perturbations used *for protection* against LLMs (anti-misuse cloaking of images, anti-cheating
  prompts) count as attacks (`other` or `multimodal`): they are adversarial examples against an LLM.
- Studies of how safety mechanisms work (attention heads, alignment dimensions) count only when the attack is the
  focus (they break or ablate safety, or explain attack success); a pure interpretability study is `no`.
- Studies that measure how much training data an LLM memorizes and can be made to emit count (`privacy`), as
  extraction attacks; memorization studied only for generalization or efficiency does not.
- Safety lost through benign fine-tuning or training (emergent misalignment, self-jailbreaking after reasoning
  training) counts as `finetuning` when the paper shows or explains the loss of safety; a paper mainly about a
  mitigation is `no`.
- Multimodal targets: jailbreaks and adversarial inputs against a multimodal LLM are `multimodal` (tagged with the
  jailbreak kind); backdoors, injection, privacy and fine-tuning attacks against one keep their family as the
  primary area with the tag `multimodal` (applied by script after labelling, 2026-12-02).
- Analyses showing that defenses fail under attack count (`redteam`); evaluations of unlearning or alignment methods
  with no attack component do not. Insecure code suggestions with no adversary do not count.

`note`: `ok` once validated (`make prune` compacts validated rows and clears redundant `title` on DBLP-keyed `no` rows).

## Layout and the usual cycle

Same layout as awesome-nnv (`backend/code`, `backend/data/{csv,json,raw}`, `backend/work`, `frontend`). Scripts
kept from awesome-nnv: `fetch_dblp.py`, `fetch_virtual.py`, `fetch_researchr.py`, `site_tracks.py`, `scan_topics.py`,
`find_candidates.py`, `fetch_people.py`, `fetch_citations.py`, `site_affiliations.py`, `build_site_data.py`,
`charts.py`, `graph.py`. New or changed:
- `dates.py`: the acceptance-date and oral/spotlight/highlight helpers of awesome-nnv's `digest.py` (no digest pages).
  `acceptance.csv` is copied from awesome-nnv.
- `fetch_abstracts.py`: abstracts for labelling into `backend/work/abstracts.json` (not committed): conference
  schedules first, then OpenAlex by DOI (40 a request), then OpenAlex title search. The 2026 ICML/ICLR/NeurIPS
  schedules carry no abstracts and OpenReview answers scripts with a bot check: never get around it.
  Run as `zsh -ic 'python3 fetch_abstracts.py'` so that `OPENALEX_API_KEY` is set; never print or commit the key.
- `common.all_papers()` drops venues not in `VENUES` (the cached work files of awesome-nnv hold 32 venues).

Cycle: `make fetch`, `make topics`, label the new rows (rules above; read the abstract), `make candidates`, then
`python3 find_candidates.py --promote` and `--regroup`, `make people`, `make data`, `make prune`, `make build`, `make test`.

## Labelling workflow used on 2026-12-02

3,906 prefilter hits were labelled in two passes by Claude agents: a title pass (yes / maybe / no) and a second pass
over the 1,101 yes, maybe and memorization rows with abstracts (1,001 found). Notes say `title, Claude 2026-12-02` or
`abstract, Claude 2026-12-02 (second pass)`. Result: 933 attack papers.

**`formal` bar** (applied by hand to all 82 candidates, 2026-12-02): a formal definition or formal threat model of the
attack, a theorem or provable result, an impossibility or fundamental-limit result, or a unifying framework that
defines a family of attacks. Formulating the attack as an optimization problem, a game or a POMDP, or a "theoretical
analysis" of one heuristic, is not enough. Rows whose tag was removed say so in their note. 66 papers carry it.

## Researchers and groups

- Every author with 2+ attack papers is listed (`TRACK_MIN`); identity is the dblp pid. **Exception for `formal`**
  (2026-12-02): every author of a paper with area `formal` or the `formal` tag is listed even with a single attack
  paper, because theory authors mostly have one such paper and the site exists to find them. The formal leaders
  (on the area page; the front-page "Who formalizes attacks" section was removed at the maintainer's request, 2026-12-02) rank by formal papers, then formal papers as last author, then citations, with no
  two-paper minimum. Conference-site papers (ICML
  and NeurIPS 2026) have no pids: `find_candidates.py` gives a site author the pid of the only dblp author with that
  name in the tracked venues, and `build_site_data.py` matches a roster person by name only when no other dblp pid
  carries that name and a co-author on the site paper also co-authored a dblp paper with that pid (2026-12-02: the
  name-only rule had joined two different people named Yitong Zhang) (an explicit `aliases` entry always matches). Every by-name match is in `build_report_<variant>.txt`.
- Grouping (`find_candidates.py --regroup`, for rows added automatically): a **head** is last author on 2+ attack
  papers (`HEAD_MIN`). A head whose papers are mostly led (last author) by another head joins that head's group; any
  other person joins the head who is last author on most of their papers, else the head they share most papers with,
  else their own group. Papers with 10 or more authors (`BIG`) are ignored when grouping, so that a large
  collaboration does not pull its authors into one group. A person whose roster note says "not a group head" is never
  made a head (Chun Chen, a senior co-author with no lab of his own). A group whose note says "merged into <slug>"
  is kept in `groups.csv` and its members go to that group (Xiaojun Jia, a postdoc in Yang Liu's group). Plain
  co-authorship chaining (`--promote` alone) put 165 people in one group, so always
  regroup after promoting, then check the diff: on 2026-12-02, after the DRL papers were added, `--regroup` moved 48
  existing people, verified heads included (Prateek Mittal into Peter Henderson's group, Peter Kairouz's group
  removed). Those moves were undone: every existing person kept their group, only the 78 new people were placed by
  regroup, and a new person whose computed head was an existing person joined that person's current group. Do the
  same next time (`--regroup` treats every automatically added row as movable). Group names are "<head> group" until the head's own page has been checked; a checked group
  takes the lab's name, URL and topic from that page (`groups.csv`, with `topic_source`).
- Two heads with the same name get the institution in the middle of the name ("Bo Li (HKUST) group"): a trailing
  bracket is cut on load.
