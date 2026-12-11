import model.neural_phase as neural_phase
from model import coherence, noise_filtering, simulate_neural_phase_locking


def test_simulate_phase_locking():
    hist, theta = simulate_neural_phase_locking(num_neurons=50, time_steps=20, seed=1)
    assert len(hist) == 20
    assert len(theta) == 50
    assert 0.0 <= hist[-1] <= 1.0


def test_coherence_increases():
    hist, _ = simulate_neural_phase_locking(num_neurons=100, time_steps=50, coupling=3.0, seed=2)
    assert hist[-1] > hist[0]


def test_noise_filtering():
    res = noise_filtering(num_neurons=80, time_steps=40)
    assert 0.0 in res
    assert all(0.0 <= v <= 1.0 for v in res.values())


def test_noise_filtering_custom_levels():
    res = noise_filtering(num_neurons=20, time_steps=10, noise_levels=(0.0, 0.3))
    assert set(res) == {0.0, 0.3}


def test_simulate_without_seed_skips_seeding():
    history, theta = simulate_neural_phase_locking(num_neurons=8, time_steps=2, seed=None)
    assert len(history) == 2
    assert len(theta) == 8


def test_coherence_empty_and_nonempty():
    assert coherence([]) == 0.0
    assert coherence([0.2, 0.6]) == 0.6


def test_pure_python_fallback(monkeypatch):
    monkeypatch.setattr(neural_phase, "_HAS_NUMPY", False)
    history, theta = neural_phase.simulate_neural_phase_locking(
        num_neurons=16, time_steps=8, noise_amp=0.2, seed=7
    )
    assert len(history) == 8
    assert len(theta) == 16
    assert 0.0 <= history[-1] <= 1.0


def test_import_without_numpy_uses_the_pure_python_path(monkeypatch):
    import builtins
    import importlib

    original = neural_phase._HAS_NUMPY
    real_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name == "numpy":
            raise ImportError("numpy disabled for this test")
        return real_import(name, *args, **kwargs)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(builtins, "__import__", blocked_import)
            importlib.reload(neural_phase)
            assert neural_phase._HAS_NUMPY is False

            quiet, theta = neural_phase.simulate_neural_phase_locking(
                num_neurons=8, time_steps=3, noise_amp=0.0, seed=3
            )
            noisy, _ = neural_phase.simulate_neural_phase_locking(
                num_neurons=8, time_steps=3, noise_amp=0.5, seed=3
            )
            assert len(quiet) == len(noisy) == 3
            assert len(theta) == 8
    finally:
        importlib.reload(neural_phase)

    assert neural_phase._HAS_NUMPY is original
