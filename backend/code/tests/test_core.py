import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import build_site_data
from common import AREA_KEYS, FORMAL_OF, TOPIC_AREA, TOPIC_KEYS, VARIANTS, FIELD_OF, assign_ids, display_title, scholar_id, VENUES, dblp_name, norm_name, not_a_paper, page_count, split_list
from scan_topics import hit


class CommonTest(unittest.TestCase):
    def test_page_count(self):
        self.assertEqual(page_count("41:1-41:30"), 30)
        self.assertEqual(page_count("97-117"), 21)
        self.assertIsNone(page_count(""))
        self.assertIsNone(page_count("e12"))

    def test_dblp_name(self):
        self.assertEqual(dblp_name("Gagandeep Singh 0001"), "Gagandeep Singh")
        self.assertEqual(dblp_name("Guy Katz"), "Guy Katz")

    def test_norm_name(self):
        self.assertEqual(norm_name("Markus Püschel"), "markus puschel")

    def test_scholar_id(self):
        self.assertEqual(scholar_id("Guy Katz", 2017, "Reluplex: An Efficient SMT Solver"), "katz2017reluplex")
        self.assertEqual(scholar_id("Gagandeep Singh 0001", 2019, "An abstract domain for certifying neural networks"),
                         "singh2019abstract")
        self.assertEqual(scholar_id("Markus Püschel", 2020, "On the Paradox"), "puschel2020paradox")

    def test_assign_ids_suffix(self):
        papers = [{"key": k, "year": 2020, "title": "Towards X", "authors": [{"name": "Li Wang"}]} for k in ("b", "a")]
        assign_ids(papers)
        self.assertEqual(sorted(p["id"] for p in papers), ["wang2020towards", "wang2020towardsb"])

    def test_display_title(self):
        self.assertEqual(display_title("CERTIFIED VS. EMPIRICAL ADVERSARIAL ROBUSTNESS VIA HYBRID CONVOLUTIONS WITH ATTENTION STOCHASTICITY"),
                         "Certified vs. Empirical Adversarial Robustness via Hybrid Convolutions with Attention Stochasticity")
        self.assertEqual(display_title("RHOPE: LLM-AUGMENTED ADAPTIVE DESIGN FOR GNNS"), "Rhope: LLM-Augmented Adaptive Design for GNNs")
        self.assertEqual(display_title("Reluplex: An Efficient SMT Solver"), "Reluplex: An Efficient SMT Solver")

    def test_split_list(self):
        self.assertEqual(split_list("a; b;;c "), ["a", "b", "c"])

    def test_every_venue_has_a_field(self):
        self.assertEqual({v["key"] for v in VENUES}, set(FIELD_OF))

    def test_toc_patterns(self):
        fse = next(v for v in VENUES if v["key"] == "fse")
        self.assertTrue(any(re.fullmatch(p, "journals/pacmse/pacmse1#FSE") for p in fse["tocs"]))
        icse = next(v for v in VENUES if v["key"] == "icse")
        self.assertFalse(any(re.fullmatch(p, "conf/icse/icse2019c") for p in icse["tocs"]))
        iclr = next(v for v in VENUES if v["key"] == "iclr")
        self.assertFalse(any(re.fullmatch(p, "conf/iclr/iclr2018w") for p in iclr["tocs"]))


class PrefilterTest(unittest.TestCase):
    def test_hits(self):
        self.assertEqual(hit("Jailbroken: How Does LLM Safety Training Fail?"), "strong")
        self.assertEqual(hit("Formalizing and Benchmarking Prompt Injection Attacks and Defenses"), "strong")
        self.assertEqual(hit("Fundamental Limitations of Alignment in Large Language Models"), "keyword")
        self.assertEqual(hit("Detecting Pretraining Data from Large Language Models"), "keyword")
        self.assertEqual(hit("Certified Adversarial Robustness via Randomized Smoothing"), "")
        self.assertEqual(hit("A Type System for Rust Lifetimes"), "")
        self.assertEqual(hit("On Large Language Models' Resilience to Coercive Interrogation"), "keyword")


class ScoreTest(unittest.TestCase):
    def test_geomean(self):
        self.assertAlmostEqual(build_site_data.geomean([0, 0, 0, 0]), 1.0)
        self.assertAlmostEqual(build_site_data.geomean([3, 0, 0, 0]), 4 ** 0.25, places=3)

    def test_score_fields_counts_each_member_share(self):
        papers = [{"venue": "uss", "authors": [{}, {}, {}, {}], "slugs": ["a", "b"]},
                  {"venue": "icml", "authors": [{}, {}], "slugs": ["a"]}]
        self.assertEqual(build_site_data.score_fields(papers, {"a"})["sec"], 0.25)
        self.assertEqual(build_site_data.score_fields(papers, {"a", "b"})["sec"], 0.5)
        self.assertEqual(build_site_data.score_fields(papers, {"a"})["ml"], 0.5)

    def test_not_a_paper(self):
        self.assertTrue(not_a_paper("fse", "Safety and robustness for deep learning with provable guarantees (keynote)"))
        self.assertTrue(not_a_paper("ccs", "Learning to Split: A Heuristic for Neural Network Verification (Invited Talk)"))
        self.assertTrue(not_a_paper("issta", "Automated debugging: past, present, and future (ISSTA impact paper award)"))
        self.assertTrue(not_a_paper("icml", "Position: Future Directions in the Theory of Graph Machine Learning"))
        self.assertFalse(not_a_paper("ccs", "A type theory for cartesian closed bicategories (Extended Abstract)"))
        self.assertFalse(not_a_paper("iccv", "Preface: A Data-driven Volumetric Prior for Few-shot Face Synthesis"))
        self.assertFalse(not_a_paper("iclr", "(Certified!!) Adversarial Robustness for Free!"))

    def test_topics_known(self):
        self.assertIn("other", TOPIC_KEYS)
        self.assertEqual(TOPIC_KEYS[0], "formal")
        for a in AREA_KEYS:
            self.assertEqual(TOPIC_AREA[FORMAL_OF[a]], a)
            self.assertEqual(TOPIC_KEYS[[TOPIC_AREA[t] for t in TOPIC_KEYS].index(a)], FORMAL_OF[a])

    def test_variants(self):
        self.assertEqual(VARIANTS["all"], AREA_KEYS)
        self.assertEqual(len(VARIANTS), 2 ** len(AREA_KEYS) - 1)
        self.assertEqual(len({tuple(v) for v in VARIANTS.values()}), len(VARIANTS))
        for k, v in VARIANTS.items():
            self.assertEqual(v, [a for a in AREA_KEYS if a in v])
            if k != "all":
                self.assertEqual(k, "-".join(v))

    def test_drl_locomotion(self):
        from scan_topics import hit_drl
        self.assertTrue(hit_drl("Rethinking Robustness Assessment: Adversarial Attacks on Learning-based Quadrupedal Locomotion Controllers"))
        self.assertTrue(hit_drl("Adversarial Attacks on Neural Network Controllers in Closed-Loop Systems"))

    def test_pai_prefilter(self):
        from scan_topics import hit_pai, hit_vlm
        self.assertTrue(hit_pai("TRAP: Hijacking VLA CoT-Reasoning via Adversarial Patches"))
        self.assertTrue(hit_pai("Stealthy World Model Manipulation via Data Poisoning"))
        self.assertTrue(hit_pai("Diffusion Policy Attacker: Crafting Adversarial Attacks for Diffusion-based Policies"))
        self.assertTrue(hit_pai("Everyday Object Meets Vision-and-Language Navigation Agent via Backdoor"))
        self.assertTrue(hit_pai("Shedding Light on VLN Robustness: A Black-box Framework for Indoor Lighting-based Adversarial Attack"))
        self.assertFalse(hit_pai("Learning Diffusion Policy from Primitive Skills for Robot Manipulation"))
        self.assertTrue(hit_pai("Too Good to Be Safe: Tricking Lane Detection in Autonomous Driving with Crafted Perturbations"))
        self.assertTrue(hit_pai("Adversarial Sensor Attack on LiDAR-based Perception in Autonomous Driving"))
        self.assertFalse(hit_pai("Cell Injection Microrobot Development and Evaluation in Microfluidic Chip"))
        self.assertFalse(hit_pai("Robotic Cardinal Vein Microinjection of Zebrafish Larvae Based on 3D Positioning"))
        self.assertTrue(hit_vlm("Agent Smith: A Single Image Can Jailbreak One Million Multimodal LLM Agents Exponentially Fast"))
        self.assertFalse(hit_vlm("Jailbreaking LLM-Controlled Robots"))
        self.assertFalse(hit_vlm("Adversarial Sensor Attack on LiDAR-based Perception in Autonomous Driving"))

    def test_fl_prefilter(self):
        from scan_topics import hit_fl
        for t in ["A Little Is Enough: Circumventing Defenses For Distributed Learning", "Deep Leakage from Gradients",
                  "R-GAP: Recursive Gradient Attack on Privacy", "See Through Gradients: Image Batch Recovery via GradInversion",
                  "Fishing for User Data in Large-Batch Federated Learning via Gradient Magnification",
                  "Eluding Secure Aggregation in Federated Learning via Model Inconsistency",
                  "The Hidden Vulnerability of Distributed Learning in Byzantium",
                  "Exploiting Unintended Feature Leakage in Collaborative Learning",
                  "Instance-wise Batch Label Restoration via Gradients in Federated Learning",
                  "Mind the Cost of Scaffold! Benign Clients May Even Become Accomplices of Backdoor Attack"]:
            self.assertTrue(hit_fl(t), t)
        for t in ["Communication-Efficient Learning of Deep Networks from Decentralized Data",
                  "Boosting Adversarial Transferability via Gradient Relevance Attack"]:
            self.assertFalse(hit_fl(t), t)

    def test_t2i_prefilter(self):
        from scan_topics import hit_t2i
        self.assertTrue(hit_t2i("SneakyPrompt: Jailbreaking Text-to-image Generative Models"))
        self.assertTrue(hit_t2i("Glaze: Protecting Artists from Style Mimicry by Text-to-Image Models"))
        self.assertTrue(hit_t2i("Extracting Training Data from Diffusion Models"))
        self.assertTrue(hit_t2i("Targeted Attack Improves Protection against Unauthorized Diffusion Customization"))
        self.assertTrue(hit_t2i("Ring-A-Bell! How Reliable are Concept Removal Methods for Diffusion Models?"))
        self.assertTrue(hit_t2i("Image Watermarks Are Provably Removable Using Generative AI"))
        self.assertTrue(hit_t2i("Robustness of AI-Image Detectors: Fundamental Limits and Practical Attacks"))
        self.assertFalse(hit_t2i("Improved Training of Generative Adversarial Networks for Image Generation"))
        self.assertFalse(hit_t2i("Denoising Diffusion Probabilistic Models"))

    def test_drl_prefilter(self):
        from scan_topics import hit_drl
        for t in ["SleeperNets: Universal Backdoor Poisoning Attacks Against Reinforcement Learning Agents",
                  "RAT: Adversarial Attacks on Deep Reinforcement Agents for Targeted Behaviors",
                  "Reward Poisoning Attacks on Offline Multi-Agent Reinforcement Learning",
                  "Adversarial Attacks On Multi-Agent Communication",
                  "Data Poisoning to Fake a Nash Equilibria for Markov Games",
                  "Adversarial Cheap Talk"]:
            self.assertTrue(hit_drl(t), t)
        for t in ["Certified Adversarial Robustness via Randomized Smoothing",
                  "Generate Subgoal Images Before Act: Unlocking the Chain-of-Thought Reasoning in Diffusion Model for Robot Manipulation",
                  "Near Optimal Exploration-Exploitation in Non-Communicating Markov Decision Processes"]:
            self.assertFalse(hit_drl(t), t)


class DatesTest(unittest.TestCase):
    def test_resolution_order(self):
        import datetime as dt
        import dates
        d = dt.date
        one = [(d(2026, 1, 25), "", "u")]
        self.assertEqual(dates.resolve("iclr", 2026, {}, one), {"date": d(2026, 1, 25), "approx": False, "cycle": "", "source": "u"})
        self.assertIsNone(dates.resolve("ccs", 2026, {}, None))


class SiteTracksTest(unittest.TestCase):
    def test_aaai_main(self):
        from site_tracks import aaai_main
        self.assertTrue(aaai_main("AAAI Technical Track on Machine Learning I"))
        self.assertTrue(aaai_main("Main Track: NLP and Machine Learning"))
        self.assertTrue(aaai_main("Machine Learning Methods"))
        self.assertTrue(aaai_main("Intelligent Robots (ROB)"))
        self.assertFalse(aaai_main("AAAI Technical Track on Safe, Robust and Responsible AI Track"))
        self.assertFalse(aaai_main("AAAI Special Track on AI Alignment"))
        self.assertFalse(aaai_main("Student Abstract Track"))
        self.assertFalse(aaai_main("IAAI Technical Track on Emerging Applications of AI"))

    def test_ijcai_main_continues(self):
        from site_tracks import main_flags
        rows = [("Invited Speakers", "a"), ("Main track", "b"), ("Machine Learning S-Z", "c"), ("Search", "d"),
                ("AI for Good", "e"), ("Survey Track", "f"), ("Demo Track", "g")]
        self.assertEqual(main_flags("ijcai", rows), [False, True, True, True, False, False, False])


if __name__ == "__main__":
    unittest.main()
