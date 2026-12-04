mkdir -p /tmp/wexp-replay && cd /tmp/wexp-replay
git clone https://github.com/WEXP-dev/wexp-check.git && git -C wexp-check checkout cfe458b5f90c0a95ad1723b7a0dbba1b8d834fae
git clone https://github.com/WEXP-dev/wexp-ref.git && git -C wexp-ref checkout 56289024c9ee748111f1f1d4f42728ffe04d8d69
git clone https://github.com/WEXP-dev/wexp-vectors.git && git -C wexp-vectors checkout edd67056873502a2c3cecf5dd2b8db71271c2f57
cd wexp-check && python3 -B -m unittest discover -s tests
PYTHONPATH=. python3 -B scripts/compare_corpora.py --baseline comparison.json . /tmp/wexp-replay/wexp-ref /tmp/wexp-replay-out.json /tmp/wexp-replay/wexp-vectors/vectors/WEXP-CORE-02-VECTORS-001/corpus.json /tmp/wexp-replay/wexp-vectors/vectors/WEXP-CORE-02-VECTORS-002/corpus.json
