"""Local, opt-in article snapshots. Never fetch URLs or forward source records."""

import json
import os
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from loguru import logger

from .feedback import _matching_topics, _normalize_topic


TOPICS = {
    "系综对接": ["ensemble docking", "系综对接"],
    "柔性对接": ["flexible docking", "flexible protein-ligand docking", "柔性对接", "柔性分子对接", "PhysDock"],
    "全原子共折叠": ["all-atom cofolding", "biomolecular cofolding", "全原子共折叠", "全原子生物分子共折叠"],
    "环肽": ["cyclic peptide", "环肽"],
    "结合自由能": ["binding free energy", "结合自由能", "BFEE3"],
    "蛋白质语言模型": ["protein language model", "蛋白质语言模型", "HyPLM"],
    "蛋白质设计": ["de novo protein design", "RFdiffusion", "蛋白质设计", "LigandMPNN"],
    "抗体设计": ["antibody design", "antibody affinity maturation", "抗体设计", "抗体亲和力成熟"],
    "构象系综": ["conformational ensemble", "构象系综"],
}


def topic_weights(records: list, today: date) -> dict[str, float]:
    if not isinstance(records, list):
        raise ValueError("Expected a list of articles")
    articles = {}
    for row in records:
        if not isinstance(row, dict) or not isinstance(row.get("title"), str):
            raise ValueError("Missing article title")
        title = " ".join(row["title"].split()).casefold()
        saved = date.fromisoformat(row["saved_at"])
        if not title or saved > today:
            raise ValueError("Invalid title or date")
        articles[title] = max(saved, articles.get(title, saved))

    counts = Counter()
    for title, saved in articles.items():
        days = (today - saved).days
        weight = next(w for end, w in [(7, 1), (30, .8), (90, .5), (180, .3), (date.max.toordinal(), .1)]
                      if days <= end)
        for topic, aliases in TOPICS.items():
            if _matching_topics(title, aliases):
                counts[topic] += weight
    return {topic: min(1.5, count * .5) for topic, count in counts.items()}


def load_interests() -> dict[str, float]:
    path = os.getenv("LOCAL_ARTICLE_SNAPSHOT")
    if not path:
        return {}
    try:
        rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        return topic_weights(rows, datetime.now(timezone(timedelta(hours=8))).date())
    except (OSError, ValueError, TypeError, KeyError):
        logger.warning("Invalid local article snapshot, skipping dynamic topics")
        return {}


def match_interests(paper, weights, config=None):
    text = f"{paper.title}\n{paper.abstract}"
    recent = max(
        ((weight, topic) for topic, weight in weights.items() if _matching_topics(text, TOPICS[topic])),
        default=(0.0, ""),
    )
    if not config:
        return recent
    normalized = _normalize_topic(text)
    bonuses = [recent]
    design = re.search(r"protein (?:sequence |binder |backbone )?design|design(?:ing)? (?:of )?(?:novel |new )?proteins?\b|蛋白质?设计", normalized)
    ai = re.search(r"\bai\b|ai蛋白|artificial intelligence|deep learning|machine learning|generative|diffusion|flow matching|language model|neural network|人工智能|深度学习|生成式|扩散模型", normalized)
    if (design and ai) or re.search(r"rfdiffusion|proteinmpnn|ligandmpnn", normalized):
        bonuses.append((float(config.get("protein_design_bonus", 0)), "AI 蛋白质设计"))
    ensemble = re.search(r"conformational ensembles?|protein ensembles?|构象(?:集合|系综)", normalized)
    representation = re.search(r"representation learning|learn(?:ing|ed) (?:\w+ ){0,3}representations?|embeddings?|tokeniz|tokenis|latent representation|表征学习|表示学习|分词器", normalized)
    if ensemble and representation and re.search(r"protein|蛋白", normalized):
        bonuses.append((float(config.get("ensemble_representation_bonus", 0)), "蛋白质构象集合表征学习"))
    return max(bonuses, key=lambda pair: pair[0])
