# Awesome Adv-ML

A data-driven static site that tracks papers on **adversarial attacks on large language models** (jailbreaks,
prompt injection and agent attacks, backdoors and poisoning, privacy and extraction attacks), on **vision-language and multimodal models** (VLMs, audio LLMs,
CLIP-style encoders, multimodal agents), on **deep reinforcement learning** agents and neural controllers (observation attacks, adversarial
policies, reward poisoning, backdoors, policy stealing), on **text-to-image and other image-generation models** (jailbreaks,
attacks on concept erasure, poisoning, membership inference, protective perturbations, watermark attacks) and on
**physical AI** (vision-language-action models and robot policies, autonomous-vehicle perception and prediction, JEPA
and other world models), on **federated learning and data privacy** (poisoning, gradient inversion, membership
inference, model inversion and model stealing) and **hardware attacks** on machine-learning models (bit flips, fault
injection, side channels) by the field's leading
researchers and groups, at thirty-one top venues grouped as [CSRankings](https://csrankings.org/) groups them, machine
learning first:

- **ML:** ICML, ICLR, NeurIPS, KDD
- **NLP:** ACL, EMNLP, NAACL
- **Sec:** CCS, S&P, USENIX Security, NDSS
- **AI:** AAAI, IJCAI
- **CV:** CVPR, ICCV, ECCV
- **SE:** FSE, ICSE, ASE, ISSTA
- **Rob:** ICRA, IROS, RSS
- **Web+IR:** WWW, SIGIR
- **DB:** SIGMOD, VLDB, ICDE
- **Mobile:** SenSys
- **DA:** DAC
- **Econ:** EC

Seven areas are tracked: attacks on large language models (from 2019), vision-language and multimodal models (from
2018), deep reinforcement learning, text-to-image models, physical AI, federated learning and hardware attacks (from 2017), each split
into topics. The **Areas** buttons in the site header choose any mix of areas (`?areas=llm-vlm`, ..., 127 views computed instantly in the browser from a single static build). Papers are main track only, from
[dblp](https://dblp.org) (CC0). Only attack papers count (new attacks, threat models and formal definitions, red
teaming and attack benchmarks), not defense-only papers. Each area's *threat models & formal definitions* topic and
the `formal` tag single out the researchers who define what an attack is.

The code is a fork of [awesome-nnv](https://github.com/dynaroars/awesome-nnv). All rules and workflows are in
[AGENT.md](AGENT.md).

## Requirements

- Python 3.10+ with `networkx`
- Hugo extended 0.156+

```bash
make fetch       # download the venues' main tracks from dblp (SPARQL)
make topics      # add new prefilter hits to topics.csv
make candidates  # rank undecided authors of attack papers
make data        # rebuild frontend/data, frontend/generated and frontend/static/data.json
make run         # local server at http://localhost:1515
make build       # production build (must show no warnings)
make prune       # remove raw caches, scratch dirs and verbose notes on validated rows
make test        # unit tests
make publish     # build and force-push the site to the gh-pages branch
```

## Setting up on another machine

Git holds the code, the hand-made data (`backend/data/csv`, `backend/data/json`) and the small paper lists read from
the conference sites and OpenAlex (`backend/work/{virtual,researchr,robotics}.jsonl.gz` and their coverage files).
The dblp paper list, the download caches and the generated site data are not committed; rebuild them with:

```bash
git clone git@github.com:dynaroars/awesome-adv-ml.git && cd awesome-adv-ml
cd backend/code && python3 fetch_dblp.py && cd ../..   # about 600 free dblp queries -> backend/work/papers.jsonl.gz
make data                                              # single site build (a few seconds)
make build
```

`make fetch` is not needed for this: it also re-reads the conference sites and queries OpenAlex, which needs an API key
and is paid.

## Licence

MIT licence (see [LICENSE](LICENSE)). Country flags in `frontend/static/img/flags/` are
from [flag-icons](https://github.com/lipis/flag-icons) (MIT licence).
