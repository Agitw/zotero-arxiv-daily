"""Tests for feedback-based recommendation adjustments."""

import json
from pathlib import Path

from tests.canned_responses import make_sample_paper
from zotero_arxiv_daily.feedback import (
    apply_feedback,
    fetch_github_issue_feedback,
    load_feedback_profile,
)


def test_topic_aliases_count_once_and_do_not_cross_fields():
    paper = make_sample_paper(title="All–atom co-folding", abstract="Benchmarks", score=5.0)
    apply_feedback([paper], {
        "positive_keywords": ["all-atom cofolding", "All atom co-folding"],
        "negative_keywords": ["cofolding benchmarks"],
    })
    assert paper.score == 6.2


def test_load_feedback_profile_returns_empty_profile_when_path_is_missing(tmp_path):
    profile = load_feedback_profile(tmp_path / "missing.json")

    assert profile.paper_feedback == {}
    assert profile.positive_keywords == []
    assert profile.negative_keywords == []


def test_apply_feedback_boosts_preferred_topics_and_penalizes_disliked_topics():
    protein = make_sample_paper(
        title="Protein design with diffusion models",
        abstract="A model for enzyme engineering.",
        score=7.0,
    )
    clinical = make_sample_paper(
        title="Clinical trial recruitment dashboard",
        abstract="Hospital workflow analytics.",
        score=8.0,
    )

    ranked = apply_feedback(
        [clinical, protein],
        {
            "positive_keywords": ["protein design", "enzyme"],
            "negative_keywords": ["clinical trial"],
        },
    )

    assert ranked[0] == protein
    assert protein.score > 8.0
    assert clinical.score < 8.0
    assert "反馈偏好" in protein.recommendation_reason
    assert "负反馈" in clinical.recommendation_reason


def test_apply_feedback_uses_explicit_paper_feedback_by_url():
    important = make_sample_paper(
        title="Important paper",
        url="https://journal.example.org/important",
        score=6.0,
    )
    ignored = make_sample_paper(
        title="Ignored paper",
        url="https://journal.example.org/ignored",
        score=9.0,
    )

    ranked = apply_feedback(
        [ignored, important],
        {
            "paper_feedback": {
                "https://journal.example.org/important": "important",
                "https://journal.example.org/ignored": "not_interested",
            }
        },
    )

    assert ranked == [important, ignored]
    assert "显式标记为重要" in important.recommendation_reason
    assert "显式标记为不感兴趣" in ignored.recommendation_reason


def test_load_feedback_profile_reads_json_file(tmp_path):
    path = tmp_path / "feedback.json"
    path.write_text(
        json.dumps(
            {
                "positive_keywords": ["protein design"],
                "paper_feedback": {"https://example.org/a": "read"},
            }
        ),
        encoding="utf-8",
    )

    profile = load_feedback_profile(path)

    assert profile.positive_keywords == ["protein design"]
    assert profile.paper_feedback == {"https://example.org/a": "read"}


def test_curated_research_keywords_boost_both_topics_without_generic_protein_matches():
    profile_path = Path(__file__).parent.parent / "config" / "feedback.json"
    profile = load_feedback_profile(profile_path)
    ensemble = make_sample_paper(
        title="Macromolecular ensemble representation learning",
        abstract="Learning a representation of protein conformational ensembles.",
        score=7.0,
    )
    mutation = make_sample_paper(
        title="Predicting functional effects of variants",
        abstract="Deep mutational scanning of protein sequences.",
        score=7.0,
    )
    generic = make_sample_paper(
        title="Protein structure and mutation mechanisms",
        abstract="We study protein structure and mutation mechanisms.",
        score=7.0,
    )

    apply_feedback([generic, ensemble, mutation], profile)

    assert ensemble.score > generic.score
    assert mutation.score > generic.score
    assert generic.score == 7.0
    assert "关键词" in ensemble.recommendation_reason
    assert "关键词" in mutation.recommendation_reason


def test_fetch_github_issue_feedback_reads_json_payloads(monkeypatch):
    requests_seen = []

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return [
                {
                    "title": "[paper-feedback] not_interested",
                    "body": '{"paper_feedback": {"https://example.org/a": "not_interested"}}',
                },
                {
                    "title": "Unrelated",
                    "body": '{"paper_feedback": {"https://example.org/b": "important"}}',
                },
            ]

    def fake_get(url, headers, params, timeout):
        requests_seen.append((url, headers, params, timeout))
        return FakeResponse()

    monkeypatch.setattr("zotero_arxiv_daily.feedback.requests.get", fake_get)

    profile = fetch_github_issue_feedback(
        repository="Agitw/zotero-arxiv-daily",
        token="github-token",
    )

    assert profile.paper_feedback == {"https://example.org/a": "not_interested"}
    assert requests_seen[0][0] == "https://api.github.com/repos/Agitw/zotero-arxiv-daily/issues"
    assert requests_seen[0][1]["Authorization"] == "Bearer github-token"
    assert requests_seen[0][2]["labels"] == "paper-feedback"
