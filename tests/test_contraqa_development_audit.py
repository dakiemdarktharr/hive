"""Hosted contract for zero-based evidence links and exact hidden-span counts."""

from scripts.contraqa_development_audit import profile_case


def test_profile_excludes_broken_link_and_counts_only_exact_raw_hidden_span():
    public = {'case_id': 'q', 'paragraphs': [
        {'paragraph_id': 0, 'text': 'x' * 1100 + 'later evidence'},
        {'paragraph_id': 1, 'text': 'visible evidence'}]}
    gold = {'case_id': 'q', 'answers': [{'answer': 'later', 'evidence_ids': [0, 2]}],
            'conflicting_answer_pairs': [[0, 1]],
            'evidences': [
                {'paragraph_id': 0, 'text': 'later evidence', 'label': 'Supports'},
                {'paragraph_id': 1, 'text': 'cleaned but not in source', 'label': 'Neutral'}]}
    counts, bad = profile_case(public, gold)
    assert bad == [2]
    assert counts['zero_id_refs'] == 1
    assert counts['valid_answer_refs'] == 1
    assert counts['invalid_answer_refs'] == 1
    assert counts['linked_hidden_evidences'] == 1
    assert counts['nonexact_evidence_texts'] == 1
    assert counts['cases_with_linked_hidden_evidence'] == 1


def test_prior_visible_occurrence_is_not_hidden():
    public = {'case_id': 'q', 'paragraphs': [
        {'paragraph_id': 0, 'text': 'needle' + 'x' * 1100 + 'needle'}]}
    gold = {'case_id': 'q', 'answers': [{'answer': True, 'evidence_ids': [0]}],
            'conflicting_answer_pairs': [],
            'evidences': [{'paragraph_id': 0, 'text': 'needle', 'label': 'Supports'}]}
    counts, bad = profile_case(public, gold)
    assert bad == []
    assert counts['linked_exact_evidences'] == 1
    assert counts['linked_hidden_evidences'] == 0
