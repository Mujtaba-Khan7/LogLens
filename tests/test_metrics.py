from eval.metrics import best_threshold

def test_threshold_separates_classes():
    t = best_threshold([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9])
    assert 0.2 < t <= 0.8