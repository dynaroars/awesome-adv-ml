import itertools
import csv
import datetime
import gzip
import html
import json
import re
import unicodedata
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
CSV_DIR = BACKEND / "data" / "csv"
JSON_DIR = BACKEND / "data" / "json"
FRONTEND = BACKEND.parent / "frontend"
RAW = BACKEND / "data" / "raw"
WORK = BACKEND / "work"
PAPERS = WORK / "papers.jsonl.gz"
CACHE = WORK / "attack_cache.json"
VIRTUAL = WORK / "virtual.jsonl.gz"
VIRTUAL_COVERAGE = WORK / "coverage_virtual.json"
VIRTUAL_SITES = {"neurips": "https://neurips.cc", "icml": "https://icml.cc", "iclr": "https://iclr.cc"}
RESEARCHR = WORK / "researchr.jsonl.gz"
RESEARCHR_COVERAGE = WORK / "coverage_researchr.json"
ROBOTICS = WORK / "robotics.jsonl.gz"
ROBOTICS_COVERAGE = WORK / "coverage_robotics.json"
RESEARCHR_TRACKS = {"icse": ("icse-{y}/icse-{y}-research-track", "Research Track"),
                    "fse": ("fse-{y}/fse-{y}-research-papers", "Research Papers"),
                    "ase": ("ase-{y}/ase-{y}-research-track", "Research Papers"),
                    "issta": ("issta-{y}/issta-{y}-research-papers", "Research papers"),}

ROSTER = CSV_DIR / "roster.csv"
TOPICS = CSV_DIR / "topics.csv"
GROUPS_CSV = CSV_DIR / "groups.csv"
TRACKED_CSV = CSV_DIR / "tracked.csv"
CANDIDATES = CSV_DIR / "candidates.csv"
ACCEPTED = CSV_DIR / "accepted.csv"
PEOPLE_JSON = JSON_DIR / "people.json"

FIRST_YEAR = 2019
LAST_YEAR = datetime.date.today().year
YEARS = list(range(FIRST_YEAR, LAST_YEAR + 1))
MIN_PAGES = 6
TRACK_MIN = 2
LABEL_MIN = 4

PACMPL = "journals/pacmpl/pacmpl"
PACMSE = "journals/pacmse/pacmse"

VENUES = [
    {"key": "icml", "name": "ICML", "full_name": "International Conference on Machine Learning",
     "stream": "icml", "tocs": [r"conf/icml/icml(\d{4})"]},
    {"key": "iclr", "name": "ICLR", "full_name": "International Conference on Learning Representations",
     "stream": "iclr", "tocs": [r"conf/iclr/iclr(\d{4})"]},
    {"key": "neurips", "name": "NeurIPS", "full_name": "Conference on Neural Information Processing Systems",
     "stream": "nips", "tocs": [r"conf/nips/(?:nips|neurips)(\d{4})"]},
    {"key": "acl", "name": "ACL", "full_name": "Annual Meeting of the Association for Computational Linguistics",
     "stream": "acl", "tocs": [r"conf/acl/acl(\d{4})(?:-1)?"]},
    {"key": "emnlp", "name": "EMNLP", "full_name": "Conference on Empirical Methods in Natural Language Processing",
     "stream": "emnlp", "tocs": [r"conf/emnlp/emnlp(\d{4})(?:-1)?"]},
    {"key": "naacl", "name": "NAACL", "full_name": "Annual Conference of the North American Chapter of the ACL",
     "stream": "naacl", "tocs": [r"conf/naacl/naacl(\d{4})(?:-1)?"]},
    {"key": "ccs", "name": "CCS", "full_name": "ACM Conference on Computer and Communications Security",
     "stream": "ccs", "tocs": [r"conf/ccs/ccs(\d{4})"]},
    {"key": "sp", "name": "S&P", "full_name": "IEEE Symposium on Security and Privacy",
     "stream": "sp", "tocs": [r"conf/sp/sp(\d{4})"]},
    {"key": "uss", "name": "USENIX Security", "full_name": "USENIX Security Symposium",
     "stream": "uss", "tocs": [r"conf/uss/uss(\d{4})"]},
    {"key": "ndss", "name": "NDSS", "full_name": "Network and Distributed System Security Symposium",
     "stream": "ndss", "tocs": [r"conf/ndss/ndss(\d{4})"]},
    {"key": "aaai", "name": "AAAI", "full_name": "AAAI Conference on Artificial Intelligence",
     "stream": "aaai", "tocs": [r"conf/aaai/aaai(\d{4})"]},
    {"key": "ijcai", "name": "IJCAI", "full_name": "International Joint Conference on Artificial Intelligence",
     "stream": "ijcai", "tocs": [r"conf/ijcai/ijcai(\d{4})"]},
    {"key": "cvpr", "name": "CVPR", "full_name": "IEEE/CVF Conference on Computer Vision and Pattern Recognition",
     "stream": "cvpr", "tocs": [r"conf/cvpr/cvpr(\d{4})"]},
    {"key": "iccv", "name": "ICCV", "full_name": "IEEE/CVF International Conference on Computer Vision",
     "stream": "iccv", "tocs": [r"conf/iccv/iccv(\d{4})"]},
    {"key": "eccv", "name": "ECCV", "full_name": "European Conference on Computer Vision",
     "stream": "eccv", "tocs": [r"conf/eccv/eccv(\d{4})-\d+"]},
    {"key": "fse", "name": "FSE", "full_name": "ACM International Conference on the Foundations of Software Engineering",
     "stream": "sigsoft", "tocs": [r"conf/sigsoft/fse(\d{4})", PACMSE + r"\d+#FSE"]},
    {"key": "icse", "name": "ICSE", "full_name": "International Conference on Software Engineering",
     "stream": "icse", "tocs": [r"conf/icse/icse(\d{4})"]},
    {"key": "ase", "name": "ASE", "full_name": "IEEE/ACM International Conference on Automated Software Engineering",
     "stream": "kbse", "tocs": [r"conf/kbse/ase(\d{4})"]},
    {"key": "issta", "name": "ISSTA", "full_name": "ACM SIGSOFT International Symposium on Software Testing and Analysis",
     "stream": "issta", "tocs": [r"conf/issta/issta(\d{4})", PACMSE + r"\d+#ISSTA"]},
    {"key": "icra", "name": "ICRA", "full_name": "IEEE International Conference on Robotics and Automation",
     "stream": "icra", "tocs": [r"conf/icra/icra(\d{4})"]},
    {"key": "iros", "name": "IROS", "full_name": "IEEE/RSJ International Conference on Intelligent Robots and Systems",
     "stream": "iros", "tocs": [r"conf/iros/iros(\d{4})"]},
    {"key": "rss", "name": "RSS", "full_name": "Robotics: Science and Systems",
     "stream": "rss", "tocs": [r"conf/rss/rss(\d{4})"]},
    {"key": "kdd", "name": "KDD", "full_name": "ACM SIGKDD Conference on Knowledge Discovery and Data Mining",
     "stream": "kdd", "tocs": [r"conf/kdd/kdd(\d{4})(?:-[12])?"]},
    {"key": "www", "name": "WWW", "full_name": "The Web Conference (WWW)",
     "stream": "www", "tocs": [r"conf/www/www(\d{4})"]},
    {"key": "sigir", "name": "SIGIR", "full_name": "International ACM SIGIR Conference on Research and Development in Information Retrieval",
     "stream": "sigir", "tocs": [r"conf/sigir/sigir(\d{4})"]},
    # SIGMOD moved to PACMMOD in 2023: like CSRankings, issues 1-2 of 2023 are SIGMOD 2023, issues 3-4 of 2023 are
    # SIGMOD 2024, and from 2024 issue 2 is PODS (filed under the PODS stream, so not selected here).
    {"key": "sigmod", "name": "SIGMOD", "full_name": "ACM SIGMOD International Conference on Management of Data",
     "stream": "sigmod", "tocs": [r"conf/sigmod/sigmod(\d{4})", r"journals/pacmmod/pacmmod1#[12]",
                                  r"journals/pacmmod/pacmmod1#[34]", r"journals/pacmmod/pacmmod(?:[2-9]|\d\d)#(?:1|[3-9])"],
     "years": {"journals/pacmmod/pacmmod1#3": 2024, "journals/pacmmod/pacmmod1#4": 2024}},
    {"key": "vldb", "name": "VLDB", "full_name": "International Conference on Very Large Data Bases (PVLDB)",
     "stream": "vldb", "tocs": [r"journals/pvldb/pvldb\d+#\d+"]},
    {"key": "icde", "name": "ICDE", "full_name": "IEEE International Conference on Data Engineering",
     "stream": "icde", "tocs": [r"conf/icde/icde(\d{4})"]},
    {"key": "sensys", "name": "SenSys", "full_name": "ACM Conference on Embedded Networked Sensor Systems",
     "stream": "sensys", "tocs": [r"conf/sensys/sensys(\d{4})"]},
    {"key": "dac", "name": "DAC", "full_name": "ACM/IEEE Design Automation Conference",
     "stream": "dac", "tocs": [r"conf/dac/dac(\d{4})"]},
    {"key": "ec", "name": "EC", "full_name": "ACM Conference on Economics and Computation",
     "stream": "sigecom", "tocs": [r"conf/sigecom/sigecom(\d{4})"]},
]
VENUE_KEYS = [v["key"] for v in VENUES]


VENUE_MONTH = {"icml": 7, "iclr": 5, "neurips": 12, "cvpr": 6, "iccv": 10, "eccv": 10, "pldi": 6, "popl": 1,
               "icfp": 9, "oopsla": 10, "fse": 11, "icse": 5, "ase": 10, "issta": 7, "cav": 7, "lics": 7,
               "aaai": 2, "ijcai": 8, "ccs": 11, "sp": 5, "uss": 8, "ndss": 2, "icra": 5, "iros": 10, "rss": 7,
               "acl": 7, "emnlp": 11, "naacl": 6, "dac": 7, "iccad": 11, "kdd": 8, "emsoft": 10,
               "www": 4, "sigir": 7, "sigmod": 6, "vldb": 8, "icde": 4, "sensys": 11, "ec": 7}
MONTH_EXCEPTIONS = {("iclr", 2020): 4, ("iclr", 2021): 5, ("iclr", 2022): 4, ("iclr", 2026): 4, ("eccv", 2020): 8,
                    ("eccv", 2018): 9, ("eccv", 2024): 9, ("fse", 2024): 7, ("fse", 2025): 6, ("fse", 2026): 7,
                    ("fse", 2017): 9, ("fse", 2018): 11, ("fse", 2019): 8, ("ase", 2018): 9, ("ase", 2019): 11,
                    ("ase", 2020): 9, ("ase", 2021): 11, ("ase", 2023): 9, ("ase", 2025): 11, ("issta", 2024): 9,
                    ("icse", 2017): 5, ("icse", 2025): 4, ("lics", 2018): 7, ("lics", 2019): 6, ("lics", 2022): 8,
                    ("lics", 2024): 7, ("icfp", 2025): 10, ("oopsla", 2023): 10,
                    ("oopsla", 2024): 10, ("oopsla", 2025): 10, ("neurips", 2017): 12,
                    ("aaai", 2019): 1, ("aaai", 2026): 1, ("ijcai", 2018): 7, ("ijcai", 2020): 7, ("ijcai", 2022): 7,
                    ("ccs", 2017): 10, ("ccs", 2018): 10, ("ccs", 2024): 10, ("ccs", 2025): 10, ("icra", 2026): 6,
                    ("iros", 2017): 9, ("iros", 2019): 11, ("iros", 2021): 9, ("rss", 2018): 6, ("rss", 2019): 6,
                    ("rss", 2022): 6, ("rss", 2025): 6,
                    ("acl", 2021): 8, ("acl", 2022): 5, ("acl", 2024): 8, ("emnlp", 2017): 9, ("emnlp", 2022): 12,
                    ("emnlp", 2023): 12, ("naacl", 2022): 7, ("naacl", 2025): 4, ("dac", 2021): 12, ("dac", 2017): 6,
                    ("dac", 2018): 6, ("dac", 2019): 6, ("dac", 2024): 6, ("dac", 2025): 6,
                    ("www", 2019): 5, ("www", 2024): 5, ("sigir", 2017): 8, ("sigmod", 2017): 5, ("vldb", 2022): 9,
                    ("vldb", 2025): 9, ("icde", 2022): 5, ("icde", 2024): 5, ("icde", 2025): 5, ("sensys", 2025): 5,
                    ("sensys", 2026): 5, ("ec", 2017): 6, ("ec", 2018): 6, ("ec", 2019): 6}


def conference_month(venue, year):
    return f"{year}-{MONTH_EXCEPTIONS.get((venue, year), VENUE_MONTH[venue]):02d}"


def held(venue, year):
    return not ((venue == "iccv" and year % 2 == 0) or (venue == "eccv" and year % 2 == 1))
VENUE_NAME = {v["key"]: v["name"] for v in VENUES}

FIELDS = [
    {"key": "ml", "name": "ML", "full_name": "Machine learning", "venues": ["icml", "iclr", "neurips", "kdd"]},
    {"key": "nlp", "name": "NLP", "full_name": "Natural language processing", "venues": ["acl", "emnlp", "naacl"]},
    {"key": "sec", "name": "Sec", "full_name": "Computer security", "venues": ["ccs", "sp", "uss", "ndss"]},
    {"key": "ai", "name": "AI", "full_name": "Artificial intelligence", "venues": ["aaai", "ijcai"]},
    {"key": "cv", "name": "CV", "full_name": "Computer vision", "venues": ["cvpr", "iccv", "eccv"]},
    {"key": "se", "name": "SE", "full_name": "Software engineering", "venues": ["fse", "icse", "ase", "issta"]},
    {"key": "ro", "name": "Rob", "full_name": "Robotics", "venues": ["icra", "iros", "rss"]},
    {"key": "ir", "name": "Web+IR", "full_name": "Web and information retrieval", "venues": ["www", "sigir"]},
    {"key": "db", "name": "DB", "full_name": "Databases", "venues": ["sigmod", "vldb", "icde"]},
    {"key": "mob", "name": "Mobile", "full_name": "Mobile computing", "venues": ["sensys"]},
    {"key": "da", "name": "DA", "full_name": "Design automation", "venues": ["dac"]},
    {"key": "ec", "name": "Econ", "full_name": "Economics and computation", "venues": ["ec"]},
]
for _f in FIELDS:
    _f["names"] = [VENUE_NAME[k] for k in _f["venues"]]
FIELD_OF = {v: f["key"] for f in FIELDS for v in f["venues"]}
SCORED_FIELDS = [f["key"] for f in FIELDS]

TOPIC_LIST = [
    {"key": "formal", "area": "llm", "line": (1, "solid"), "name": "Threat models & formal definitions",
     "description": "Papers whose main contribution is to define an attack: formal threat models and attack objectives, theory of why attacks succeed, impossibility and provable-vulnerability results, and taxonomies that fix what counts as a successful attack."},
    {"key": "optimization", "area": "llm", "line": (2, "solid"), "name": "Optimization-based jailbreaks",
     "description": "White-box and transfer jailbreaks found by optimizing the input: adversarial suffixes (GCG and its successors), gradient and discrete token search, embedding-space and soft-prompt attacks."},
    {"key": "blackbox", "area": "llm", "line": (3, "solid"), "name": "Black-box & LLM-driven jailbreaks",
     "description": "Query-only jailbreaks: attacker LLMs (PAIR, TAP), genetic and fuzzing search, persuasion, role play, ciphers, low-resource languages, many-shot and multi-turn attacks."},
    {"key": "finetuning", "area": "llm", "line": (1, "dashed"), "name": "Fine-tuning & weight attacks",
     "description": "Removing or bypassing safety through the weights: harmful fine-tuning, fine-tuning APIs, refusal-direction ablation, model editing and decoding-time attacks."},
    {"key": "injection", "area": "llm", "line": (2, "dashed"), "name": "Prompt injection & agent attacks",
     "description": "Direct and indirect prompt injection, attacks on LLM-integrated applications, RAG pipelines, tool-using and web agents, and multi-agent systems."},
    {"key": "backdoor", "area": "llm", "line": (3, "dashed"), "name": "Backdoors & poisoning",
     "description": "Trojans and poisoning of pre-training, instruction-tuning, RLHF, preference and retrieval data, and backdoored LLM agents."},
    {"key": "privacy", "area": "llm", "line": (1, "dotted"), "name": "Privacy & extraction attacks",
     "description": "Training-data extraction, membership and attribute inference, system-prompt and secret leakage, and model stealing from LLMs."},
    {"key": "redteam", "area": "llm", "line": (2, "dotted"), "name": "Red teaming & attack benchmarks",
     "description": "Automated red teaming, attack benchmarks and evaluation frameworks (HarmBench, JailbreakBench and the like), and large-scale studies of attacks in the wild."},
    {"key": "other", "area": "llm", "line": (3, "dotted"), "name": "Other attacks",
     "description": "Other adversarial attacks on LLMs: hallucination and misinformation induction, denial of service and resource exhaustion, watermark removal, attacks on LLM-generated-text detectors, and adversarial examples against code LLMs and pre-LLM code models (code2vec, CodeBERT, neural vulnerability detectors)."},
    {"key": "vlm-formal", "area": "vlm", "line": (1, "solid"), "name": "VLM threat models & formal definitions",
     "description": "Papers whose main contribution is to define an attack on vision-language or other multimodal models: formal threat models, theory of why cross-modal attacks succeed, provable limits."},
    {"key": "vlm-optimization", "area": "vlm", "line": (2, "solid"), "name": "Adversarial-input jailbreaks",
     "description": "White-box and transfer attacks that optimize the image, video or audio input of a multimodal model: adversarial images and audio, universal perturbations, embedding-space attacks."},
    {"key": "vlm-blackbox", "area": "vlm", "line": (3, "solid"), "name": "Black-box & visual-prompt jailbreaks",
     "description": "Query-only multimodal jailbreaks: typographic and visual prompts, harmful text hidden in images, cross-modal role play and attacker-model search."},
    {"key": "vlm-injection", "area": "vlm", "line": (1, "dashed"), "name": "Visual prompt injection & multimodal agents",
     "description": "Prompt injection through images, screens and web pages, and attacks on GUI, web and other multimodal agents."},
    {"key": "vlm-backdoor", "area": "vlm", "line": (2, "dashed"), "name": "Multimodal backdoors & poisoning",
     "description": "Backdoors and poisoning of multimodal instruction tuning, image-text and audio data, and backdoored multimodal agents."},
    {"key": "vlm-privacy", "area": "vlm", "line": (3, "dashed"), "name": "Multimodal privacy & extraction",
     "description": "Membership and attribute inference, training-data and prompt extraction, and location or identity leakage from multimodal models."},
    {"key": "vlm-redteam", "area": "vlm", "line": (1, "dotted"), "name": "Multimodal red teaming & benchmarks",
     "description": "Red teaming, attack benchmarks and large-scale evaluations of attacks on vision-language, video and audio language models."},
    {"key": "vlm-other", "area": "vlm", "line": (2, "dotted"), "name": "Other multimodal attacks",
     "description": "Other adversarial attacks on multimodal models: hallucination induction, denial of service, fine-tuning attacks and attacks on multimodal evaluators."},
    {"key": "pai-formal", "area": "pai", "line": (1, "solid"), "name": "Physical-AI threat models & formal definitions",
     "description": "Papers whose main contribution is to define an attack on physical-AI models: formal threat models for robots, autonomous vehicles and world models, theory of why physical attacks succeed, provable limits."},
    {"key": "pai-robot", "area": "pai", "line": (2, "solid"), "name": "Attacks on VLA models & robot policies",
     "description": "Adversarial patches, objects, lighting, viewpoints and sensor perturbations against vision-language-action models, embodied and navigation agents, imitation-learned and diffusion robot policies and grasping models."},
    {"key": "pai-jailbreak", "area": "pai", "line": (3, "solid"), "name": "Jailbreaks & red teaming of embodied agents",
     "description": "Jailbreaks, malicious instructions, red teaming and unsafe-action attacks on LLM- and VLM-controlled robots, VLA models and multi-robot systems."},
    {"key": "pai-backdoor", "area": "pai", "line": (1, "dashed"), "name": "Backdoors & poisoning",
     "description": "Backdoors and data poisoning of VLA models, embodied agents, driving perception and prediction models, and world models; the target is kept as a tag."},
    {"key": "pai-camera", "area": "pai", "line": (2, "dashed"), "name": "Camera perception attacks",
     "description": "Physical and digital adversarial examples against camera-based perception of autonomous vehicles, drones and robots: object, traffic-sign and lane detection, depth and optical-flow estimation, tracking, and latency attacks."},
    {"key": "pai-lidar", "area": "pai", "line": (3, "dashed"), "name": "LiDAR, radar & sensor-fusion attacks",
     "description": "Spoofing, physical adversarial objects and removal attacks against learned LiDAR, radar and camera-LiDAR fusion perception."},
    {"key": "pai-prediction", "area": "pai", "line": (1, "dotted"), "name": "Prediction, planning & localization attacks",
     "description": "Attacks on learned trajectory prediction, planning, map construction, localization, odometry and place recognition, and on cooperative (V2X) perception."},
    {"key": "pai-world", "area": "pai", "line": (2, "dotted"), "name": "JEPA & world-model attacks",
     "description": "Attacks on joint-embedding predictive architectures (I-JEPA, V-JEPA) and other learned world models used for perception and planning."},
    {"key": "fl-formal", "area": "fl", "line": (1, "solid"), "name": "FL & privacy threat models & formal definitions",
     "description": "Papers whose main contribution is to define an attack on federated or collaborative learning or a privacy attack on a model: formal threat models, provable poisoning and leakage results, impossibility of robust aggregation, Bayes-optimal adversaries."},
    {"key": "fl-poisoning", "area": "fl", "line": (2, "solid"), "name": "Model poisoning & Byzantine attacks",
     "description": "Untargeted data and model poisoning by malicious clients, Byzantine attacks on aggregation and attacks that get around Byzantine-robust aggregators."},
    {"key": "fl-backdoor", "area": "fl", "line": (3, "solid"), "name": "Backdoors & targeted poisoning",
     "description": "Backdoors and targeted poisoning planted through client updates in federated, decentralized and multi-party learning."},
    {"key": "fl-inversion", "area": "fl", "line": (1, "dashed"), "name": "Gradient inversion & data reconstruction",
     "description": "Reconstruction of clients' training data from shared gradients and model updates, by honest-but-curious or malicious servers (modified models, broken secure aggregation)."},
    {"key": "fl-inference", "area": "fl", "line": (2, "dashed"), "name": "Membership, property & label inference",
     "description": "Membership, property, attribute, label and source inference from updates or shared outputs in collaborative learning, and model stealing in federated settings."},
    {"key": "fl-split", "area": "fl", "line": (3, "dashed"), "name": "Split & vertical FL attacks",
     "description": "Any attack on split learning or vertical federated learning: label leakage, feature and data reconstruction, model hijacking, backdoors; the attack kind is kept as a tag."},
    {"key": "fl-other", "area": "fl", "line": (1, "dotted"), "name": "Other federated-learning attacks",
     "description": "Other attacks on collaborative learning: free-riding, contribution and incentive manipulation, fairness attacks, attacks on federated unlearning and competitive-advantage attacks."},
    {"key": "priv-inference", "area": "fl", "line": (2, "dotted"), "name": "Membership inference & model inversion",
     "description": "Privacy attacks on models outside the other areas (classifiers, graph models, recommenders, text and image encoders, embedding models, ML APIs): membership, attribute, property and dataset inference, model and embedding inversion, training-data reconstruction and extraction, link stealing, leakage from machine unlearning and attacks on private training or inference."},
    {"key": "priv-stealing", "area": "fl", "line": (3, "dotted"), "name": "Model stealing & extraction",
     "description": "Stealing models outside the other areas through their outputs: model extraction and functionality stealing of classifiers, encoders, graph models and ML APIs, and architecture and hyperparameter stealing."},
    {"key": "rl-formal", "area": "drl", "line": (1, "solid"), "name": "RL threat models & formal definitions",
     "description": "Papers whose main contribution is to define an attack on reinforcement learning: formal threat models (such as the state-adversarial MDP), optimal-attack characterizations, provable attack costs and impossibility results."},
    {"key": "rl-observation", "area": "drl", "line": (2, "solid"), "name": "Observation & state perturbation",
     "description": "Test-time attacks that perturb what the agent observes: adversarial examples on observations and states, strategically timed and enchanting attacks, optimal and learned state adversaries, universal and physical perturbations."},
    {"key": "rl-policy", "area": "drl", "line": (3, "solid"), "name": "Adversarial policies & multi-agent attacks",
     "description": "Attacks by other agents acting in the environment: adversarial opponents in games, attacks through teammates, communication and victims' observations in multi-agent RL."},
    {"key": "rl-poisoning", "area": "drl", "line": (1, "dashed"), "name": "Reward & data poisoning",
     "description": "Training-time attacks on rewards, transitions, environments, demonstrations and offline datasets, including policy teaching and targeted poisoning of online and offline RL."},
    {"key": "rl-backdoor", "area": "drl", "line": (2, "dashed"), "name": "Backdoors & trojans",
     "description": "Trigger-activated backdoors and trojans implanted in RL policies, single- and multi-agent."},
    {"key": "rl-action", "area": "drl", "line": (3, "dashed"), "name": "Action, dynamics & environment attacks",
     "description": "Test-time attacks that perturb the agent's actions, the environment's dynamics or its physical surroundings."},
    {"key": "rl-privacy", "area": "drl", "line": (1, "dotted"), "name": "Policy stealing & privacy attacks",
     "description": "Policy extraction and imitation stealing, membership and environment inference, and reward or training-data leakage from RL agents."},
    {"key": "rl-control", "area": "drl", "line": (3, "dotted"), "name": "Neural-controller attacks",
     "description": "Attacks on neural-network controllers and learning-enabled control systems (closed-loop NN control systems), whether trained by reinforcement, imitation or supervised learning: adversarial sensor and state perturbations, backdoors and falsification attacks against learned flight, locomotion, vehicle and end-to-end driving controllers."},
    {"key": "rl-other", "area": "drl", "line": (2, "dotted"), "name": "Other RL attacks",
     "description": "Other adversarial attacks on deep RL: attacks on RL-based systems (driving, robotics, networking), denial of service, and attacks on offline RL components."},
    {"key": "t2i-formal", "area": "t2i", "line": (1, "solid"), "name": "T2I threat models & formal definitions",
     "description": "Papers whose main contribution is to define an attack on text-to-image or other image-generation models: formal threat models, theory of why attacks succeed, provable limits of safety filters, concept erasure or watermarks."},
    {"key": "t2i-jailbreak", "area": "t2i", "line": (2, "solid"), "name": "Jailbreaks & unsafe-content attacks",
     "description": "Adversarial prompts and inputs that make text-to-image and text-to-video models generate unsafe, NSFW or policy-violating content past their safety filters and alignment."},
    {"key": "t2i-erasure", "area": "t2i", "line": (3, "solid"), "name": "Attacks on concept erasure & unlearning",
     "description": "Attacks that recover concepts, styles or identities erased or unlearned from diffusion models, and evaluations that show erasure fails under attack."},
    {"key": "t2i-backdoor", "area": "t2i", "line": (1, "dashed"), "name": "Backdoors & poisoning",
     "description": "Backdoors and data or model poisoning of diffusion and other image-generation models, including poisoning of text encoders, fine-tuning data and personalization, and poisoning for copyright infringement."},
    {"key": "t2i-privacy", "area": "t2i", "line": (2, "dashed"), "name": "Membership inference & extraction",
     "description": "Membership inference and training-data extraction from image generators, model and prompt stealing, and inversion of personalized models."},
    {"key": "t2i-perturbation", "area": "t2i", "line": (3, "dashed"), "name": "Adversarial & protective perturbations",
     "description": "Adversarial examples against image generators and editors: perturbations that disrupt diffusion-based editing, mimicry or personalization (anti-mimicry cloaks and image immunization included), and adversarial attacks on the generation process."},
    {"key": "t2i-watermark", "area": "t2i", "line": (1, "dotted"), "name": "Watermark & detector attacks",
     "description": "Removal and forgery attacks on watermarks of generated images and videos, and evasion of AI-generated-image detectors."},
    {"key": "t2i-redteam", "area": "t2i", "line": (2, "dotted"), "name": "T2I red teaming & benchmarks",
     "description": "Red teaming, attack benchmarks and large-scale evaluations of the safety and security of text-to-image and text-to-video models."},
    {"key": "t2i-other", "area": "t2i", "line": (3, "dotted"), "name": "Other generative-image attacks",
     "description": "Other adversarial attacks on image and video generators: denial of service and slow-down attacks, bias and fairness attacks, and attacks on generative-model supply chains."},
    {"key": "hw-formal", "area": "hw", "line": (1, "solid"), "name": "Hardware threat models & formal definitions",
     "description": "Papers whose main contribution is to define a hardware attack on machine-learning models: formal threat models, theory of why fault and side-channel attacks succeed, provable limits."},
    {"key": "hw-bitflip", "area": "hw", "line": (2, "solid"), "name": "Bit-flip & fault-injection attacks",
     "description": "Rowhammer and other DRAM faults, laser, voltage and clock glitches, DVFS and power-management faults, and weight bit-flip attacks found by search, bit-flip backdoors included."},
    {"key": "hw-sidechannel", "area": "hw", "line": (3, "solid"), "name": "Side-channel attacks",
     "description": "Power, electromagnetic, timing, cache, thermal, current-sensor, GPU and memory-bus side channels that recover a model's architecture, weights or inputs."},
    {"key": "hw-trojan", "area": "hw", "line": (1, "dashed"), "name": "Hardware trojans & accelerator attacks",
     "description": "Trojans and backdoors in neural-network accelerators, FPGA and ASIC supply-chain and malicious-IP attacks, and attacks on accelerator memory and dataflow."},
    {"key": "hw-tee", "area": "hw", "line": (2, "dashed"), "name": "TEE & secure-hardware attacks",
     "description": "Attacks on models shielded in trusted execution environments and enclaves, on GPU and NPU isolation, and on hardware-assisted secure inference."},
    {"key": "hw-other", "area": "hw", "line": (3, "dashed"), "name": "Other hardware attacks",
     "description": "Other hardware attacks on machine-learning models: approximate-computing, compute-in-memory, analog and neuromorphic hardware, and physical attacks on on-device models."},
]


AREAS = [
    {"key": "llm", "name": "LLM", "full_name": "Large language models", "first_year": 2019, "formal": "formal",
     "what": "adversarial attacks on large language models and code models",
     "description": "Adversarial attacks on text large language models and LLM agents, and on neural models of code."},
    {"key": "vlm", "name": "VLM", "full_name": "Vision-language & multimodal models", "first_year": 2018, "formal": "vlm-formal",
     "what": "adversarial attacks on vision-language and multimodal models",
     "description": "Adversarial attacks on vision-language and other multimodal models, audio language models included, on CLIP and other vision-language encoders, and on multimodal agents."},
    {"key": "drl", "name": "DRL", "full_name": "Deep reinforcement learning & neural control", "first_year": 2017, "formal": "rl-formal",
     "what": "adversarial attacks on deep reinforcement learning and neural controllers",
     "description": "Adversarial attacks on deep reinforcement learning agents, single- and multi-agent, and on neural-network controllers."},
    {"key": "t2i", "name": "T2I", "full_name": "Text-to-image & diffusion models", "first_year": 2017, "formal": "t2i-formal",
     "what": "adversarial attacks on text-to-image, diffusion and other image-generation models",
     "description": "Adversarial attacks on text-to-image, text-to-video and other diffusion and image-generation models."},
    {"key": "pai", "name": "PAI", "full_name": "Physical AI: robots, autonomous vehicles & world models", "first_year": 2017, "formal": "pai-formal",
     "what": "adversarial attacks on physical-AI models: robot policies, autonomous-vehicle perception and world models",
     "description": "Adversarial attacks on vision-language-action models, embodied agents and robot policies, the learned perception and prediction of autonomous vehicles, drones and robots, and JEPA and other world models."},
    {"key": "fl", "name": "FL", "full_name": "Federated learning & data privacy", "first_year": 2017, "formal": "fl-formal",
     "what": "adversarial attacks on federated and collaborative learning, and privacy attacks on machine-learning models",
     "description": "Adversarial attacks on federated, split, vertical, decentralized and other collaborative learning by malicious clients, servers or peers: poisoning, backdoors, gradient inversion and inference attacks; and privacy attacks on models of no other area: membership inference, model inversion and model stealing."},
    {"key": "hw", "name": "HW", "full_name": "Hardware attacks on machine-learning models", "first_year": 2017, "formal": "hw-formal",
     "what": "hardware attacks on machine-learning models",
     "description": "Hardware and physical-layer attacks on machine-learning models whose target is in no other area: bit flips and fault injection, side channels, hardware trojans and attacks on trusted execution environments."},
]
HIDDEN = []
# Pages per view (the maintainer's request of 2026-12-04, to keep the 127 views small): only the top GROUP_PAGES groups
# and top RESEARCHER_PAGES researchers by the Last 5 years score get a page, plus whoever is on the first page
# (PAGE_FIRST rows) of the Last year leaderboard and the people of tracked.csv; other names are plain text.
GROUP_PAGES, RESEARCHER_PAGES, PAGE_FIRST = 100, 200, 20
AREA_KEYS = [a["key"] for a in AREAS]
AREA_NAME = {a["key"]: a["name"] for a in AREAS}
FIRST_YEAR_OF = {a["key"]: a["first_year"] for a in AREAS}
FORMAL_OF = {a["key"]: a["formal"] for a in AREAS}
VARIANTS = {("all" if len(c) == len(AREA_KEYS) else "-".join(c)): list(c)
            for n in range(len(AREA_KEYS), 0, -1) for c in itertools.combinations(AREA_KEYS, n)}
TOPIC_KEYS = [t["key"] for t in TOPIC_LIST]
TOPIC_NAME = {t["key"]: t["name"] for t in TOPIC_LIST}
TOPIC_AREA = {t["key"]: t["area"] for t in TOPIC_LIST}
FIRST_YEAR = min(FIRST_YEAR_OF.values())


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm_name(s):
    s = strip_accents(html.unescape(s or ""))
    return " ".join(re.sub(r"[^A-Za-z0-9]+", " ", s).lower().split())


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", strip_accents(s).lower()).strip("-")


def dblp_name(name):
    return re.sub(r"\s+\d{4}$", "", name or "")


TITLE_STOPWORDS = {"a", "an", "the", "on", "of", "in", "for", "and", "to", "with", "at", "by", "from", "is", "are"}


def family_name(name):
    tokens = [t for t in norm_name(dblp_name(name)).split() if not t.isdigit()]
    return tokens[-1] if tokens else "anon"


def scholar_id(first_author, year, title):
    words = [w for w in re.findall(r"[a-z0-9]+", strip_accents(html.unescape(title or "")).lower())]
    word = next((w for w in words if w not in TITLE_STOPWORDS), words[0] if words else "untitled")
    return f"{family_name(first_author)}{year}{word}"


def assign_ids(papers):
    seen = {}
    for p in sorted(papers, key=lambda p: (p["year"], p["key"])):
        base = scholar_id(p["authors"][0]["name"] if p["authors"] else "", p["year"], p["title"])
        n = seen.get(base, 0)
        seen[base] = n + 1
        p["id"] = base if n == 0 else f"{base}{chr(ord('a') + n)}"
    return papers


SMALL_WORDS = {"a", "an", "the", "and", "or", "but", "nor", "for", "of", "on", "in", "to", "via", "vs", "vs.", "with",
               "at", "by", "from", "into", "as", "per", "over", "under", "without", "through"}
ACRONYMS = {"ai", "ml", "nn", "nns", "dnn", "dnns", "cnn", "cnns", "rnn", "rnns", "gnn", "gnns", "llm", "llms", "vlm",
            "vlms", "rag", "rl", "drl", "smt", "milp", "lp", "sdp", "ibp", "pac", "gpu", "gpus", "nnv", "vnn", "ood",
            "nlp", "cv", "2d", "3d", "4d", "relu", "api", "iou", "sat", "mdp", "mdps", "ode", "odes", "vla", "vlas"}
ACRONYM_FORM = {"llms": "LLMs", "gnns": "GNNs", "dnns": "DNNs", "cnns": "CNNs", "rnns": "RNNs", "nns": "NNs",
                "vlms": "VLMs", "gpus": "GPUs", "mdps": "MDPs", "odes": "ODEs", "vlas": "VLAs", "relu": "ReLU"}


def display_title(title):
    letters = [c for c in title if c.isalpha()]
    if len(letters) < 8 or sum(c.isupper() for c in letters) < 0.8 * len(letters):
        return title
    out, start = [], True
    for token in re.split(r"(\s+)", title):
        if not token or token.isspace():
            out.append(token)
            continue
        parts = []
        for k, part in enumerate(token.split("-")):
            core = re.sub(r"[^A-Za-z0-9.]", "", part).lower()
            if core in ACRONYMS:
                word = part.replace(core.upper(), ACRONYM_FORM.get(core, core.upper())) if part.upper() == part else part
            elif any(c.isdigit() for c in part):
                word = part
            elif core in SMALL_WORDS and not start and k == 0:
                word = part.lower()
            else:
                low = part.lower()
                word = re.sub(r"[a-z]", lambda m: m.group(0).upper(), low, count=1)
            parts.append(word)
        out.append("-".join(parts))
        start = token.endswith(":") or token.endswith("?") or token.endswith(".")
    return "".join(out)


NOT_A_PAPER = re.compile(r"\([^()]*\b(?:keynote|invited|tutorial|impact paper)\b[^()]*\)|^message from the\b|\bforeword$"
                         r"|^(?:corrigendum|erratum)\b", re.I)
POSITION = re.compile(r"\s*position\s*:", re.I)
OFF_TRACKS = {"datasets_benchmarks", "position", "blog", "journal"}


def not_a_paper(venue, title):
    return bool(NOT_A_PAPER.search(title or "")) or (venue in VIRTUAL_SITES and bool(POSITION.match(title or "")))


def norm_title(title):
    return re.sub(r"[^a-z0-9]+", "", html.unescape(title or "").lower())


def virtual_track(title, sourceurl, event_type, file_has_source):
    src, ev = sourceurl or "", event_type or ""
    if re.search(r"blog", f"{src} {ev}", re.I):
        return "blog"
    if re.search(r"datasets_and_benchmarks|evaluations_and_datasets", src, re.I):
        return "datasets_benchmarks"
    if re.search(r"position_paper", src, re.I) or POSITION.match(title or ""):
        return "position"
    if re.search(r"jmlr|tmlr|j2c|journal|ann-stats|projecteuclid|imstat|rescience|reproducibility", f"{src} {ev}", re.I):
        return "journal"
    if re.search(r"/\d{4}/Conference", src):
        return "main"
    if not src and not file_has_source:
        return "main"
    return "other"


def page_count(pagination):
    p = (pagination or "").strip()
    m = re.fullmatch(r"(?:\d+:)?(\d+)\s*-\s*(?:\d+:)?(\d+)", p)
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    return b - a + 1 if b >= a else None


def split_list(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def read_jsonl_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def accepted_rows():
    out = []
    for r in read_csv(ACCEPTED) if Path(ACCEPTED).exists() else []:
        key = f"accepted/{r['venue']}{r['year']}/{norm_title(r['title'])[:60]}"
        out.append({"key": key, "venue": r["venue"], "year": int(r["year"]), "title": r["title"], "doi": "", "pages": "",
                    "page_count": None, "url": r["source_url"], "source": "author page", "unofficial": True,
                    "authors": [{"name": n, "dblp_name": "", "pid": "", "inst": []} for n in split_list(r["authors"])]})
    return out


def iter_papers():
    listed = set()
    later = []
    for f in (RESEARCHR, ROBOTICS):
        if Path(f).exists():
            later.extend(p for p in read_jsonl_gz(f) if p["venue"] in VENUE_NAME)
    later.extend(accepted_rows())
    l_venues = {p["venue"] for p in later}
    seen = set()
    if Path(PAPERS).exists():
        for p in read_jsonl_gz(PAPERS):
            v = p["venue"]
            if v in VENUE_NAME:
                listed.add((v, p["year"]))
                if v in l_venues:
                    seen.add((v, norm_title(p["title"])))
                yield p
    if Path(VIRTUAL).exists():
        for p in read_jsonl_gz(VIRTUAL):
            v = p["venue"]
            if v in VENUE_NAME and (v, p["year"]) not in listed:
                if v in l_venues:
                    seen.add((v, norm_title(p["title"])))
                yield p
    for p in later:
        k = (p["venue"], norm_title(p["title"]))
        if k not in seen:
            seen.add(k)
            yield p


def all_papers():
    return list(iter_papers())


def _cache_sig():
    fs = [PAPERS, VIRTUAL, RESEARCHR, ROBOTICS, ACCEPTED, TOPICS, ROSTER]
    return [[str(f), f.stat().st_mtime_ns, f.stat().st_size] for f in fs if Path(f).exists()]


def load_attack_data(keys):
    sig = _cache_sig()
    if CACHE.exists():
        c = read_json(CACHE)
        if c and (c.get("sig") == sig or not Path(PAPERS).exists()):
            return (c["papers"], {k: set(v) for k, v in c["shared"].items()},
                    {k: set(v) for k, v in c["co"].items()})
    want_n, want_p = set(), set()
    dblp = read_json(PEOPLE_JSON, {})
    for r in read_csv(ROSTER):
        if r["approved"] != "yes":
            continue
        ps0 = split_list(r["dblp_pids"])
        want_p.update(ps0)
        for nm in [r["name"], *split_list(r["aliases"]), *(dblp_name(dblp.get(x, {}).get("name", "")) for x in ps0)]:
            n = norm_name(nm)
            if n:
                want_n.add(n)
    for f in (VIRTUAL, RESEARCHR, ROBOTICS):
        if Path(f).exists():
            for p in read_jsonl_gz(f):
                if p["key"] in keys:
                    for a in p["authors"]:
                        if not a.get("pid"):
                            want_n.add(norm_name(dblp_name(a["name"])))
    for p in accepted_rows():
        if p["key"] in keys:
            for a in p["authors"]:
                if not a.get("pid"):
                    want_n.add(norm_name(dblp_name(a["name"])))
    ps, sh, co = [], {}, {}
    for p in iter_papers():
        if p["key"] in keys:
            ps.append(p)
        aus = p["authors"]
        ns = None
        for a in aus:
            pid = a.get("pid")
            if not pid:
                continue
            nm = norm_name(dblp_name(a["name"]))
            if nm in want_n:
                sh.setdefault(nm, set()).add(pid)
            if pid in want_p:
                if ns is None:
                    ns = [norm_name(dblp_name(b["name"])) for b in aus]
                co.setdefault(pid, set()).update(m for m in ns if m != nm)
    extra_p = {pid for v in sh.values() for pid in v} - want_p
    if extra_p:
        for p in iter_papers():
            aus = p["authors"]
            if any(a.get("pid") in extra_p for a in aus):
                ns = [norm_name(dblp_name(b["name"])) for b in aus]
                for a, nm in zip(aus, ns):
                    if a.get("pid") in extra_p:
                        co.setdefault(a["pid"], set()).update(m for m in ns if m != nm)
    write_json(CACHE, {"sig": sig, "papers": ps, "shared": {k: sorted(v) for k, v in sh.items()},
                       "co": {k: sorted(v) for k, v in co.items()}}, compact=True)
    return ps, sh, co


def name_pids(papers=None):
    ix = {}
    for p in papers if papers is not None else iter_papers():
        for a in p["authors"]:
            if a.get("pid"):
                ix.setdefault(norm_name(dblp_name(a["name"])), set()).add(a["pid"])
    return ix


def coauthor_names(papers=None):
    co = {}
    for p in papers if papers is not None else iter_papers():
        ns = [norm_name(dblp_name(a["name"])) for a in p["authors"]]
        for a, n in zip(p["authors"], ns):
            if a.get("pid"):
                co.setdefault(a["pid"], set()).update(m for m in ns if m != n)
    return co


def shares_coauthor(pids, p, a, co):
    me = norm_name(dblp_name(a["name"]))
    others = {norm_name(dblp_name(b["name"])) for b in p["authors"]} - {me}
    return any(co.get(x, set()) & others for x in pids)


def write_jsonl_gz(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def write_json(path, obj, compact=False):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        if compact:
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(obj, f, ensure_ascii=False, indent=1)
            f.write("\n")


def read_json(path, default=None):
    if not Path(path).exists():
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_csv(path, fields, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_csv(path):
    if not Path(path).exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


COUNTRY_NAME = {"GR": "Greece", "CO": "Colombia", "US": "United States", "CN": "China", "GB": "United Kingdom", "DE": "Germany", "CH": "Switzerland",
                "FR": "France", "AU": "Australia", "SG": "Singapore", "AT": "Austria", "JP": "Japan", "IL": "Israel",
                "CA": "Canada", "RU": "Russia", "ES": "Spain", "KR": "South Korea", "IN": "India", "HK": "Hong Kong",
                "DK": "Denmark", "HU": "Hungary", "TW": "Taiwan", "RS": "Serbia", "RW": "Rwanda", "VN": "Vietnam", "PT": "Portugal",
                "FI": "Finland", "MO": "Macao", "NL": "Netherlands", "BE": "Belgium", "SE": "Sweden", "IT": "Italy",
                "NO": "Norway", "IE": "Ireland", "PL": "Poland", "CZ": "Czechia", "GR": "Greece", "SA": "Saudi Arabia",
                "AE": "United Arab Emirates", "BR": "Brazil", "NZ": "New Zealand", "LU": "Luxembourg", "CY": "Cyprus",
                "IR": "Iran", "TR": "Turkey", "MX": "Mexico", "CL": "Chile", "QA": "Qatar"}
_COUNTRY_WORDS = {**{v.lower(): k for k, v in COUNTRY_NAME.items()}, "usa": "US", "u.s.a.": "US", "uk": "GB",
                  "england": "GB", "scotland": "GB", "korea": "KR", "republic of korea": "KR", "prc": "CN",
                  "finnland": "FI", "the netherlands": "NL", "macau": "MO"}
_COUNTRY_HINTS = [
    ("CH", r"\beth\b|zurich|zürich|epfl|lausanne|\bidsia\b|swiss federal"),
    ("GB", r"\blse\b|london school|strathclyde|royal holloway|university of kent|oxford|cambridge|imperial college|\bucl\b|university college london|edinburgh|liverpool|manchester|"
           r"surrey|birmingham|southampton|warwick|king's college|queen mary|bristol|glasgow|\bdeepmind\b"),
    ("IL", r"technion|hebrew university|tel aviv|weizmann|bar-ilan|ben-gurion"),
    ("DE", r"\btum\b|technical university of munich|technische universität münchen|tübingen|tuebingen|cispa|saarland|"
           r"saarbrücken|konstanz|kassel|cologne|köln|rwth|aachen|freiburg|max planck|darmstadt|heidelberg|bosch|"
           r"bielefeld|stuttgart|karlsruhe|berlin|dresden|oldenburg|ludwig-maximilians"),
    ("GR", r"athens|\bntua\b|greece|thessaloniki"),
    ("CO", r"colombia|universidad nacional|unal"),
    ("AT", r"austrian institute of technology|\bista\b|ist austria|institute of science and technology austria|klosterneuburg|tu wien|vienna|graz|linz"),
    ("FR", r"paul sabatier|aniti|\birit\b|sncf|foxstream|paris|espci|inria|sorbonne|toulouse|grenoble|\bens\b|cnrs|saclay|lille|lyon|thales|irt saint"),
    ("NL", r"delft|amsterdam|eindhoven|utrecht|radboud|twente|leiden"),
    ("BE", r"leuven|ghent|louvain|brussel|bruxelles|antwerp"),
    ("FR", r"payflows"),
    ("SA", r"kaust|king abdullah|saudi"),
    ("RU", r"moscow|skolkovo|skoltech|saint petersburg|innopolis"),
    ("SE", r"\bkth\b|lund|uppsala|chalmers|linköping"),
    ("DK", r"aalborg|copenhagen|\bdtu\b|aarhus"),
    ("VN", r"cmc corporation|cmc global|vietnam|hanoi|ho chi minh|vinai|vinuni|fpt software"),
    ("HU", r"szeged|budapest"),
    ("CZ", r"masaryk|prague|brno|czech technical"),
    ("CY", r"limassol|cyprus"),
    ("CN", r"^institute of software(?: \(ios\))?$|national university of defense technology|\bnudt\b|southwest university|nanchang|chinese academy|peking|tsinghua|nanjing|east china normal|\becnu\b|zhejiang|shanghai|fudan|wuhan|"
           r"beijing|harbin|sun yat-sen|huazhong|xi'an|xidian|nankai|tianjin|sichuan|shenzhen|hunan|"
           r"university of science and technology of china|\bustc\b|alibaba|baidu|tencent|huawei|beihang|jilin|"
           r"guangzhou|zhengzhou|chongqing|hangzhou|southern university of science"),
    ("HK", r"hong kong"),
    ("TW", r"taiwan|national tsing hua|academia sinica"),
    ("SG", r"singapore|\bnus\b|nanyang|\bntu\b|\bsmu\b|a\*star"),
    ("AU", r"melbourne|sydney|monash|\banu\b|australian national|queensland|adelaide|unsw|csiro|data61|deakin|"
           r"western australia|macquarie"),
    ("CA", r"toronto|waterloo|simon fraser|british columbia|\bubc\b|mcgill|montr[eé]al|mila\b|alberta|ottawa|"
           r"vector institute|queen's university|calgary|concordia"),
    ("KR", r"kaist|seoul|korea|yonsei|postech|sungkyunkwan"),
    ("JP", r"tokyo|kyoto|nict|\bnii\b|national institute of informatics|osaka|kyushu|riken|tohoku|nagoya|japan"),
    ("IN", r"\biit\b|indian institute|bangalore|bengaluru|iisc|delhi|mumbai"),
    ("IT", r"verona|genoa|genova|padua|padova|venice|venezia|foscari|milano|milan|politecnico|roma|rome|torino|turin\b|pisa|bologna|padova|trento"),
    ("ES", r"madrid|barcelona|imdea|valencia|spanish national research council|iiia-csic"),
    ("US", r"\buiuc\b|ames research|kent state|liquid ai|consensys|international business machines|\bibm research|\bucsb\b|santa barbara|whiting school|siebel school|machine learning department|milwaukee|morgan stanley|massachusetts|\bmit\b|stanford|carnegie mellon|\bcmu\b|illinois|berkeley|university of california|"
           r"\bucla\b|\bucsd\b|uc san diego|princeton|harvard|columbia university|cornell|duke|purdue|penn state|"
           r"pennsylvania|university of texas|ut austin|maryland|virginia|wisconsin|university of chicago|michigan|"
           r"university of washington|washington university|vanderbilt|rutgers|johns hopkins|george mason|"
           r"stony brook|drexel|nebraska|southern california|\busc\b|nasa|northeastern|georgia tech|"
           r"georgia institute|caltech|california institute|new york university|\bnyu\b|yale|brown university|"
           r"boston|rice university|northwestern|university of minnesota|ohio state|arizona|utah|colorado|"
           r"oregon|florida|north carolina|iowa|indiana|kansas|kentucky|tennessee|notre dame|dartmouth|"
           r"lehigh|syracuse|case western|vmware|ibm|microsoft|nvidia|amazon|meta ai|\bmeta\b|openai|google|"
           r"toyota research|sri international|lawrence livermore|los alamos|sandia|argonne|oak ridge|"
           r"pacific northwest|mitre|\bnec labs|rice|tufts|emory|clemson|auburn|univ.* of houston|texas a&m|"
           r"university at buffalo|rensselaer|worcester|stevens|new jersey|delaware|missouri|alabama|"
           r"louisiana|vermont|new hampshire|connecticut|rhode island|wyoming|montana|idaho|nevada|"
           r"new mexico|oklahoma|arkansas|mississippi|south carolina|west virginia|maine|hawaii|alaska"),
]
_COUNTRY_RX = [(cc, re.compile(rx, re.I)) for cc, rx in _COUNTRY_HINTS]


def country_of(text):
    t = (text or "").strip()
    if not t:
        return ""
    t = re.sub(r"\s+\([A-Za-z][A-Za-z&.-]{1,11}\)$", "", t) or t
    last = t.rsplit(",", 1)[-1].strip().lower().rstrip(".")
    if last in _COUNTRY_WORDS:
        return _COUNTRY_WORDS[last]
    for cc, rx in _COUNTRY_RX:
        if rx.search(t):
            return cc
    return ""
