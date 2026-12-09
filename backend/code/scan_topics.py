import argparse
import collections
import re
import sys

from common import FIRST_YEAR_OF, TRACK_MIN, ROSTER, all_papers, TOPICS, norm_title, read_csv, split_list, write_csv

MODEL = (r"\bllms?\b|language models?|\bgpts?\b|gpt-|chatgpt|chatbot|\bagents?\b|agentic|\bvlms?\b|\bmllms?\b|\blvlms?\b"
         r"|\blrms?\b|vision[- ]language|multi-?modal|instruction|aligned|alignment|rlhf|human feedback|preference"
         r"|\bprompts?\b|prompting|in-context|\brag\b|retrieval[- ]augmented|code (generation|models?|completion|assistant|llm)"
         r"|copilot|assistant|foundation models?|generative|text generation|reasoning models?|chain[- ]of[- ]thought"
         r"|refusal|fine[- ]?tun|tool[- ]?(use|using|calling|augmented)|web agent|computer[- ]use|chat models?|\bllama|mistral"
         r"|claude|gemini|large reasoning|\bsafety[- ]?(aligned|training|tuned|tuning)|guardrail|moderation"
         r"|tokeniz|unlearn")
CHECK = (r"attack|adversar|backdoor|poison|trojan|jailbr|inject|red[- ]?team|hijack|exploit|threat|vulnerab|unsafe"
         r"|\bsafe\b|safety|harmful|harm\b|misuse|malicious|extract|steal|membership|memoriz|leak|privacy|training data"
         r"|pre-?training data|manipulat|evasion|evad|bypass|circumvent|break|compromis|subvert|overrid|undermin|refusal"
         r"|decept|deceiv|trigger|stealth|tamper|sleeper|sabotag|exfiltrat|spoof|denial[- ]of[- ]service|sponge|overthink"
         r"|limitation|impossib|fundamental|coerc|weaponi|abuse|misalign|disinform|misinform"
         r"|fool|trick|hazard|secur|forger|forging|forged|persua|cipher|obfuscat|disguis|scrub")
STRONG = (r"jailbr|prompt injection|injection attack|red[- ]?team|adversarial (suffix|suffixes|prompt)|universal (and transferable )?adversarial"
          r"|(llms?|language models?|gpt|agents?|vlms?|mllms?|chatbots?).{0,60}(attack|backdoor|poison|trojan)"
          r"|(attack|backdoor|poison|trojan)\w*.{0,60}(llms?|language models?|gpt|agents?|vlms?|mllms?|chatbots?)"
          r"|training data extraction|extracting training data|model stealing|stealing .{0,30}model|membership inference"
          r"|harmful fine-?tun|compromises safety|safety alignment|adversarial(ly)? align|refusal|instruction hierarchy")
AUTHOR = (r"attack|adversar|backdoor|poison|trojan|jailbr|inject|red[- ]?team|hijack|exploit|threat|vulnerab|harm|safe"
          r"|misuse|malicious|extract|steal|membership|memoriz|leak|privacy|manipulat|bypass|break|compromis|refusal"
          r"|limitation|align|robust|secur|trigger|stealth|decept|coerc")
MODEL_RX, CHECK_RX, STRONG_RX, AUTHOR_RX = (re.compile(p, re.I) for p in (MODEL, CHECK, STRONG, AUTHOR))
TOPIC_FIELDS = ["key", "venue", "year", "title", "decision", "area", "topic", "tags", "screen", "checked", "note"]


def hit(title, listed_author=False):
    if STRONG_RX.search(title):
        return "strong"
    if MODEL_RX.search(title) and CHECK_RX.search(title):
        return "keyword"
    if listed_author and AUTHOR_RX.search(title):
        return "author"
    return ""



RL_MODEL = (r"reinforcement learning|\b(deep )?rl\b|\bdrl\b|\bmarl\b|\bdqn\b|deep q|q-learning|actor-critic|policy gradient"
            r"|\bpolic(y|ies)\b|multi-?agent|reward|markov decision|\bmdps?\b|self-play|atari|mujoco|starcraft|game-playing"
            r"|two-player|competitive games?|markov games?|nash equilibri|decision transformer|trajectory optimization|world models?"
            r"|locomotion|legged|quadruped|learning-based control|learned control|neural network control"
            r"|neural (network )?controll|\bnn[- ]?control|\bnncs\b|learning[- ]enabled|closed[- ]loop|controllers?\b"
            r"|end-to-end driving|self-driving (car|model)|steering (angle|model)|autonomous driving (model|polic|agent)")
RL_CHECK = (r"attack|adversarial (example|perturb|polic|agent|state|observation|input|noise|trigger|teammate|opponent|manipulation)"
            r"|poison|backdoor|trojan|perturb|steal|evasion|fool|vulnerab|threat model|hijack|tamper|spoof|trigger"
            r"|membership|leak|malicious|sabotag|inception|subvert|imperceptib|deceiv|decept|optimal adversary|security analysis"
            r"|how private|privacy attack|evaluating (the )?robustness|adversarial (features|directions)")
RL_STRONG = (r"(reinforcement learning|\b(deep )?rl\b|\bdrl\b|\bmarl\b|\bdqn\b|polic(y|ies)|reward|multi-?agent|\bagents?\b).{0,80}"
             r"(attack|poison|backdoor|trojan|adversarial (example|perturbation|polic|agent|state|observation)|steal)"
             r"|(attack|poison|backdoor|trojan|steal)\w*.{0,80}(reinforcement learning|\b(deep )?rl\b|\bdrl\b|\bmarl\b|\bdqn\b"
             r"|polic(y|ies)|reward|multi-?agent|\bagents?\b)"
             r"|adversarial polic|reward poisoning|policy (teaching|stealing|extraction)|environment poisoning|state-adversarial")
RL_MODEL_RX, RL_CHECK_RX, RL_STRONG_RX = (re.compile(p, re.I) for p in (RL_MODEL, RL_CHECK, RL_STRONG))


RL_RECALL = {norm_title(t) for t in [
    "Adversarial Cheap Talk",
    "Illusory Attacks: Information-theoretic detectability matters in adversarial attacks",
    "Rigorous Agent Evaluation: An Adversarial Approach to Uncover Catastrophic Failures",
    "Efficient Preference Poisoning Attack on Offline RLHF",
]}


def hit_drl(title, listed_author=False):
    if norm_title(title) in RL_RECALL:
        return "recall"
    if RL_STRONG_RX.search(title):
        return "strong"
    if RL_MODEL_RX.search(title) and RL_CHECK_RX.search(title):
        return "keyword"
    return ""


VLM_MODEL = (r"\bvlms?\b|\blvlms?\b|\bmllms?\b|vision[- ]language|multi-?modal|computer[- ]use agent"
             r"|audio[- ]language|speech language model|video[- ]?llm|large audio")
PAI_MODEL = (r"\bvlas?\b|vision[- ]language[- ]action|embodied|physical ai|robot|humanoid|vision[- ]and[- ]language|navigation agent|\bvln\b"
             r"|diffusion[- ]based polic|diffusion polic|visuomotor|imitation[- ]learn|imitation polic|\bgrasp"
             r"|\bjepa\b|joint[- ]embedding predictive|world models?")
VLM_CHECK = (r"attack|adversar|jailbr|prompt injection|injection attack|injecting|poison|backdoor|trojan|hijack|patch attack|adversarial patch|perturbation|steal"
             r"|\bleak|membership|red[- ]?team|vulnerab|threat|malicious|fool|decei|decept|trigger|unsafe|harmful|exploitable"
             r"|physical sensor|safety risk")
PERCEPTION_MODEL = (r"autonomous (driving|vehicles?|systems?|cars?)|self-driving|driverless|automated driving|\blidar|\bradar|mmwave"
                    r"|lane (detection|keeping|centering)|automated lane|trajectory (prediction|forecasting)|motion (prediction|forecasting)"
                    r"|traffic (signs?|lights?)|sensor fusion|multi-sensor|camera-based perception|perception (modules?|systems?|stacks?)"
                    r"|collaborative perception|cooperative perception|bird'?s?[- ]eye|\bbev\b|depth estimation|optical flow|stereo (matching|depth)"
                    r"|3d (object )?detect|visual odometry|\bslam\b|place recognition|(vehicle|robot|visual|lidar) localization"
                    r"|object tracking|visual tracking|\buavs?\b|drones?|quadrotor|robot|unmanned")
PERCEPTION_CHECK = (r"attack|adversarial (example|patch|object|perturbation|texture|camouflage|scenario|maneuver|trajector|light|shadow)"
                    r"|backdoor|poison|spoof|fool|evad|evasion|trojan|deceiv|decept|hijack|tamper|phantom|trick")
VLM_MODEL_RX, VLM_CHECK_RX, PAI_MODEL_RX = re.compile(VLM_MODEL, re.I), re.compile(VLM_CHECK, re.I), re.compile(PAI_MODEL, re.I)
PERCEPTION_MODEL_RX, PERCEPTION_CHECK_RX = re.compile(PERCEPTION_MODEL, re.I), re.compile(PERCEPTION_CHECK, re.I)


def hit_vlm(title, listed_author=False):
    if VLM_MODEL_RX.search(title) and VLM_CHECK_RX.search(title):
        return "keyword"
    return ""


def hit_pai(title, listed_author=False):
    if PAI_MODEL_RX.search(title) and VLM_CHECK_RX.search(title):
        return "keyword"
    if PERCEPTION_MODEL_RX.search(title) and PERCEPTION_CHECK_RX.search(title):
        return "perception"
    return ""


T2I_MODEL = (r"diffusion models?|diffusion-based (image|video|generat|editing)|latent diffusion|stable diffusion"
             r"|text-to-(image|video|3d)|\bt2[iv]\b|image (generation|generators?|synthesis|editing)|video (generation|generators?|diffusion)"
             r"|generative (image|models?)|image generative|\bgans?\b|generative adversarial networks?|deepfakes?"
             r"|ai-generated (images?|content|videos?)|generated images|dreambooth|textual inversion|personali[sz]ed (generation|diffusion)"
             r"|concept erasure|erased concepts?|concept (removal|unlearning)|unlearned diffusion|style mimicry|mimicry|artists?|artworks?"
             r"|(image|diffusion|visual|generated|generative).{0,40}watermark|watermark.{0,40}(image|diffusion|generated|generative)"
             r"|ai-image|image detectors?|generated[- ]images?|customi[sz]ation")
T2I_CHECK = (r"attack|jailbr|(?<!generative )adversar|backdoor|trojan|poison|membership|extract|steal|nsfw|unsafe|harmful"
             r"|inappropriate|red[- ]?team|circumvent|bypass|reviv|resurrect|protect|immuni[sz]|cloak|anti-|mimicry"
             r"|watermark (removal|forgery|attack)|remov(e|ing|al) (of )?watermark|forg|evad|evasion|copyright|infring|privacy|leak"
             r"|vulnerab|threat|malicious|safety filter|exploit|reliab|removable|unauthori|fool")
T2I_ROBUST = r"((image|diffusion|visual|generated|generative).{0,40}watermark|watermark.{0,40}(image|generated)|ai-image|image detectors?).{0,60}robust|robust.{0,60}((image|diffusion|visual).{0,20}watermark|ai-image|image detectors?)"
T2I_MODEL_RX, T2I_CHECK_RX, T2I_ROBUST_RX = re.compile(T2I_MODEL, re.I), re.compile(T2I_CHECK, re.I), re.compile(T2I_ROBUST, re.I)


def hit_t2i(title, listed_author=False):
    if T2I_MODEL_RX.search(title) and T2I_CHECK_RX.search(title):
        return "keyword"
    if T2I_ROBUST_RX.search(title):
        return "robust"
    return ""

FL_MODEL = (r"federat|\bfl\b|collaborative (deep |machine )?learning|distributed (deep |machine )?learning|distributed (sgd|training|optimi[sz]ation)"
            r"|byzantine|byzantium|split learning|split neural|split inference|vertical(ly)? (federat|partition)|decentrali[sz]ed (learning|training|sgd|optimi|federat)"
            r"|gossip|peer-to-peer learning|swarm learning|secure aggregation|model updates?|local (model|updates?)|malicious (clients?|servers?|participants?)"
            r"|honest-but-curious|curious server|multi-party (machine )?learning|fedmd|fedavg|fedprox|scaffold|robust aggregat|aggregators?\b")
FL_CHECK = (r"attack|adversar|backdoor|poison|trojan|malicious|byzantine|leak|inversion|invert|reconstruct|membership|infer|steal|extract"
            r"|privacy|privat|free-?rid|manipulat|evad|evasion|elud|circumvent|stealth|threat|vulnerab|compromis|exploit|breach|hijack|spoof"
            r"|(user|private|client|training) data|break|expos|unveil|curse|dishonest|corrupt|recover|restor|obtain|false sense|secur|tamper|sabotag|fool|deceiv|decept")
FL_GRAD = (r"gradients?.{0,50}(leak|inversion|invert|privacy|recover|reconstruct|extract|reveal|disclos|steal)"
           r"|(leak|inversion|invert|recover|reconstruct|extract|reveal|steal)\w*.{0,50}gradients?"
           r"|gradinversion|gradient inversion|gradient matching attack")
FL_MODEL_RX, FL_CHECK_RX, FL_GRAD_RX = (re.compile(p, re.I) for p in (FL_MODEL, FL_CHECK, FL_GRAD))
NOT_GRAD = re.compile(r"adversarial (examples?|attacks?|perturbation)|gradient-based (adversarial|attack)|gradient (masking|obfuscat)(?!.*(federat|privacy))|gradient descent attack|projected gradient|policy gradient|fast gradient|sign gradient|gradient-free|zeroth|black-box", re.I)

def hit_fl(title, listed_author=False):
    if FL_MODEL_RX.search(title) and FL_CHECK_RX.search(title):
        return "keyword"
    if FL_GRAD_RX.search(title) and not NOT_GRAD.search(title):
        return "gradient"
    return ""


# Scope change of 2026-12-03 (CLIP -> vlm, code models -> llm, privacy attacks on any model -> fl, hardware -> hw).
SCOPE_ATT = re.compile(r"attack|adversar|backdoor|trojan|poison|jailbreak|steal|extract|inversion|membership|inference attack|leak|evasion|perturb|fool|hijack|exploit|threat|vulnerab|manipulat|tamper|spoof|fault|flip|evade|red[- ]team", re.I)
SCOPE = {
 "vlm": re.compile(r"\bclip\b|vision[- ]language pre-?train|\bvlp\b|image[- ]text|text[- ]image (?:retriev|match)|multimodal (?:contrastive|encoder|pre-?train)|cross-modal retriev|vision-language (?:encoder|model)s? .*(?:pre-?train|contrastive)|zero-shot classif|\bblip\b|\balign\b model", re.I),
 "llm": re.compile(r"\bcode\b|program (?:repair|synthesis|comprehension)|source[- ]code|code (?:model|search|completion|summari|generation|clone)|neural code|binary code|clone detect|vulnerability detect|authorship attribution of (?:source|code)|pre-?trained models? of code|codebert|copilot|code llm", re.I),
 "fl": re.compile(r"membership|embedding inversion|\binversion\b|model inversion|inversion attack|attribute inference|property inference|data reconstruction|reconstruction attack|reconstruct(?:ing)? (?:training|private)|training[- ]data extraction|data extraction|model (?:stealing|extraction)|steal(?:ing)?\b|extraction attack|functionality|knockoff|privacy (?:attack|leak|risk|threat|audit|vulnerab)|leak(?:age|s)? (?:of )?(?:private|training|sensitive)|link stealing|label[- ]only|dataset inference|de-?anonymi|re-?identif|memoriz|auditing (?:differential|dp|private)|differential privacy .*(?:attack|audit)|unlearning .*(?:attack|leak|privacy)|privacy .*unlearning", re.I),
 "hw": re.compile(r"bit[- ]?flip|rowhammer|row hammer|fault (?:injection|attack)|fault[- ]injection|side[- ]channel|power (?:analysis|side)|electromagnetic|\bem\b (?:side|leak)|timing (?:attack|side|leak)|cache (?:attack|side|timing)|hardware (?:trojan|attack|backdoor|fault|security)|accelerator|\bfpga\b|\bgpu\b.*(?:attack|leak|side)|dvfs|voltage|laser (?:fault|inject)|clock glitch|memory (?:fault|error)|\bdram\b|\btee\b|enclave|trustzone|weight (?:attack|perturbation)|parameter (?:attack|corrupt)|soft error|physical (?:side|leak)|\bpower\b|current sensor|thermal|on-chip|\bchip\b|hardware|circuit|memory|\bcache\b|microarchitectur|processor|\bcpu\b|sensor-based", re.I),
}


def scope_hit(area, title):
    return "scope" if SCOPE[area].search(title) and SCOPE_ATT.search(title) else ""


def hit_hw(title, listed_author=False):
    return scope_hit("hw", title)


HITS = {"llm": lambda t, a=False: hit(t, a) or scope_hit("llm", t), "vlm": lambda t, a=False: hit_vlm(t, a) or scope_hit("vlm", t),
        "drl": hit_drl, "t2i": hit_t2i, "pai": hit_pai, "fl": lambda t, a=False: hit_fl(t, a) or scope_hit("fl", t), "hw": hit_hw}


def listed(p, pids, names):
    return any(a["pid"] in pids if a["pid"] else a["name"] in names for a in p["authors"])


def main():
    ap = argparse.ArgumentParser(description="Add every paper whose title may be about an adversarial attack in a tracked area (LLM, VLM, deep RL, text-to-image, physical AI, federated learning) to topics.csv, undecided, and mark which areas' filters it hits (screen).")
    ap.add_argument("--dry-run", action="store_true", help="only print the counts")
    ap.add_argument("--area", action="append", help="only run this area's filter (repeatable; default: all areas)")
    args = ap.parse_args()
    rows = read_csv(TOPICS)
    known = {r["key"] for r in rows}
    papers = all_papers()
    yes_keys = {r["key"] for r in rows if r["decision"] == "yes"}
    yes = collections.Counter(a["pid"] for p in papers if p["key"] in yes_keys for a in p["authors"] if a["pid"])
    roster = [r for r in read_csv(ROSTER) if r["approved"] == "yes"
              and sum(yes[x] for x in split_list(r["dblp_pids"])) >= TRACK_MIN]
    pids = {pid for r in roster for pid in split_list(r["dblp_pids"])}
    names = {n for r in roster for n in [r["name"], *split_list(r["aliases"])]}
    counts, added, touched = collections.Counter(), [], set()
    decided = {(r["venue"], norm_title(r["title"])): r for r in rows if r["decision"] and r["title"]}
    live = {p["key"] for p in papers}
    for p in papers:
        old = decided.get((p["venue"], norm_title(p["title"])))
        if p["key"] in known or not old or old["key"] in live:
            continue
        added.append({**old, "key": p["key"], "year": p["year"], "title": p["title"],
                      "note": f"{old['note']}; carried over from {old['key']}"})
        known.add(p["key"])
    by_key = {r["key"]: r for r in rows + added}
    for p in papers:
        for area, test in HITS.items():
            if args.area and area not in args.area:
                continue
            if p["year"] < FIRST_YEAR_OF[area]:
                continue
            kind = test(p["title"], listed(p, pids, names))
            if not kind:
                continue
            counts[(area, p["venue"], kind)] += 1
            r = by_key.get(p["key"])
            if r is None:
                r = {"key": p["key"], "venue": p["venue"], "year": p["year"], "title": p["title"], "decision": "",
                     "area": "", "topic": "", "tags": "", "screen": area, "checked": "", "note": f"prefilter {area} {kind}"}
                added.append(r)
                by_key[p["key"]] = r
            elif area not in split_list(r["screen"]):
                r["screen"] = "; ".join([*split_list(r["screen"]), area])
                r["note"] = f"{r['note']}; prefilter {area} {kind}"
                touched.add(p["key"])
    for (area, venue, kind), n in sorted(counts.items()):
        print(f"{area:4} {venue:8} {kind:8} {n}", file=sys.stderr)
    print(f"{len(added)} new candidates, {len(touched)} rows newly screened for another area, {len(rows)} already in topics.csv", file=sys.stderr)
    if not args.dry_run:
        rows.extend(added)
        rows.sort(key=lambda r: (r["venue"], int(r["year"]), r["title"].lower(), r["key"]))
        write_csv(TOPICS, TOPIC_FIELDS, rows)


if __name__ == "__main__":
    main()
