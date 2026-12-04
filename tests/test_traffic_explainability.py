import pytest
from ai_engine.traffic.explainability import rank_importance


def test_rank_importance():
    rows = rank_importance(['speed', 'density', 'minute'], [2, 6, 0])
    assert [r['feature'] for r in rows] == ['density', 'speed', 'minute']
    assert [r['importance'] for r in rows] == pytest.approx([.75, .25, 0])


def test_ties_are_deterministic():
    assert rank_importance(['z', 'a'], [1, 1])[0]['feature'] == 'a'


@pytest.mark.parametrize('names,weights', [([], []), (['a'], [1, 2]), (['a', 'a'], [1, 2]), (['a'], [-1]), (['a'], [0]), (['a'], [float('nan')]), (['a'], [float('inf')])])
def test_invalid_importance(names, weights):
    with pytest.raises(ValueError):
        rank_importance(names, weights)
