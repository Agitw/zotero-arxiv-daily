import json
from datetime import date, timedelta
from unittest.mock import Mock

import pytest
from omegaconf import OmegaConf

from tests.canned_responses import make_sample_paper, make_sample_corpus
from zotero_arxiv_daily.interests import topic_weights, load_interests, match_interests


@pytest.mark.parametrize("title,expected", [
    ("Diffusion models for de novo protein design", .6),
    ("AI蛋白质设计", .6),
    ("Protein conformational ensemble representation learning", .8),
    ("蛋白质构象集合表征学习与AI蛋白质设计", .8),
    ("Machine learning for protein expression", 0),
    ("Conformational ensemble of small molecules using embeddings", 0),
    ("Protein conformational ensembles from NMR", 0),
])
def test_protein_focus(config, title, expected):
    paper = make_sample_paper(title=title, abstract="study")
    assert match_interests(paper, {}, config.reranker.hybrid_llm)[0] == expected
from zotero_arxiv_daily.reranker.hybrid_llm import HybridLlmReranker


def test_history():
    today = date(2026, 12, 14)
    rows = [{"title": f"环肽 {i}", "saved_at": (today - timedelta(days=i)).isoformat()}
            for i in (7, 8, 31, 91, 181)]
    assert topic_weights(rows + rows, today)["环肽"] == pytest.approx(1.35)
    assert topic_weights(rows + [{"title": "环肽设计", "saved_at": today.isoformat()}], today)["环肽"] == 1.5


def test_snapshot_ranking(tmp_path, monkeypatch):
    path = tmp_path / "local.json"
    monkeypatch.setenv("LOCAL_ARTICLE_SNAPSHOT", str(path))
    path.write_text("invalid", encoding="utf-8")
    assert load_interests() == {}
    path.write_text(json.dumps([{"title": "私人环肽笔记", "saved_at": "2020-01-01"}]), encoding="utf-8")
    cfg = OmegaConf.create({"executor": {}, "reranker": {"hybrid_llm": {
        "llm_candidate_num": 2, "llm_global_candidate_num": 1, "llm_interest_slots": 1,
        "llm_high_impact_candidate_num": 1,
    }, "venue_bonuses": {"Journal": 1}}})
    monkeypatch.setattr(HybridLlmReranker, "_make_embedding_client", lambda self: None)
    ranker = HybridLlmReranker(cfg)
    monkeypatch.setattr(ranker, "prepare_corpus_embeddings", lambda corpus: [[1., 0.]])
    monkeypatch.setattr(ranker, "_score_candidate_batch", lambda batch, evidence: [.8] * len(batch))
    ranker.embedding_client = Mock()
    ranker.embedding_client.encode.return_value = [[1., 0.], [.8, .6], [.6, .8]]
    papers = [make_sample_paper(title=t, abstract="test") for t in ("A", "B", "Cyclic peptide")]
    papers[1].venue = "Journal"
    ranker.rerank(papers, make_sample_corpus(1))
    assert [p.llm_selection_reason for p in papers] == ["global", None, "interest_reserve"]
    assert papers[2].score == pytest.approx(7.45)
    assert "环肽" in papers[2].recommendation_reason
    assert "私人" not in papers[2].recommendation_reason

    monkeypatch.delenv("LOCAL_ARTICLE_SNAPSHOT")
    assert load_interests() == {}
    assert ranker.select_llm_candidate_indices(papers, [.9, .8, .6]) == [0, 1]
    cfg.executor.feedback_path = str(path)
    path.write_text(json.dumps({"positive_keywords": ["cyclic peptide"]}), encoding="utf-8")
    assert ranker.select_llm_candidate_indices(papers, [.9, .8, .6]) == [0, 2]
