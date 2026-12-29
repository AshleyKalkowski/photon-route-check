# Photon Route Check

**Ashley Kalkowski, with OpenAI Codex**

The [public snapshot](https://github.com/AshleyKalkowski/photon-route-check/tree/9aeffbfbce0614c640b7403a0b2ba015baa33889) at `9aeffbfbce0614c640b7403a0b2ba015baa33889` contains the evidence described here. [research.json](research.json) records the byte length and SHA-256 of each file in that commit. Its README hash refers to the version before this documentation update.

[Research article](https://ashleykalkowski.com/research/photonic-routes/) · [Download version 1.0](https://ashleykalkowski.com/demos/photon-route-check-1.0.zip) · [Citation](CITATION.cff)

## What changed after calibration

The published ordering reduces modeled travel by **43.75%** on the nominal table. Applying the same row order to the calibrated targets increases travel by **5.43%** relative to the recorded order. The nearest-neighbor rule reduces travel by **36.50%** on that calibrated table. These comparisons use the recorded order of each table as its own baseline.

| Targets | Blocks | Recorded order | Published order | Nearest neighbor |
| --- | ---: | ---: | ---: | ---: |
| Nominal | 38 | 1800.0000000000 | 1012.5000000000 | 1260.0000000000 |
| Calibrated | 18 | 2805.6005464319 | 2957.9139782466 | 1781.6805639509 |

Each score is **degrees per closed block**. For every move, the calculation takes the largest absolute change among four motor angles. A block visits 36 settings and returns to the first. The model assumes parallel motion at equal speed without angle wrapping. Repeated blocks share the same target patterns and provide no independent timing evidence. Acceleration, settling and exposure time are outside the model. The nearest-neighbor rule carries no optimality guarantee.

## Input records and attribution

Robert Stárek, Martin Bielak and Miroslav Ježek provide the [target records](https://doi.org/10.5281/zenodo.17302724) and [experimental context](https://doi.org/10.1088/2058-9565/ae1320). Radim Hošák, Robert Stárek and Miroslav Ježek describe the [published ordering](https://doi.org/10.1364/OE.26.032878). The comparison here applies that order to both tables and adds a nearest-neighbor baseline.

| Pinned input | Role | SHA-256 |
| --- | --- | --- |
| [CaseErefv3.json](https://raw.githubusercontent.com/RobStarek/mda-tomo/f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment/CaseErefv3.json) | Nominal angles | `bb7ffe41954e1f513119c18558e1e14e4fe7ef16d73d3af3d351ce3cf4f70e7b` |
| [CaseEv4test.json](https://raw.githubusercontent.com/RobStarek/mda-tomo/f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment/CaseEv4test.json) | Calibrated angles | `1d7bf053a801cf2bfbebc4592e7770066bec028a01e3a81e05d97b806653cffd` |
| [2q_6s.sol](https://raw.githubusercontent.com/rhosak/tomo-tsp/71b6a94f7041787b0a216d751c63db7ea8b6bc3e/2q_6s.sol) | Row permutation | `4ffe89d25d6122163eb4af21c2fc03266ee646ad52b89c5e9811b93b1f71432f` |

## Replay the comparison

Use Python 3.9 or newer with the standard library. The following command fetches the three pinned files into memory, checks their hashes and prints the scores above.

```sh
python verify.py --fetch
```

For an offline run, save the three raw inputs unchanged beside `verify.py` and run the following command.

```sh
python verify.py CaseErefv3.json CaseEv4test.json 2q_6s.sol
```

## Check the download

Use the [stable download link](https://ashleykalkowski.com/demos/photon-route-check-1.0.zip). It issues a short-lived redirect for each request. The 8,791-byte version 1.0 ZIP has this SHA-256 digest.

```text
fe0236b73db5863deba29afde704b14783a0629ea96dd73ed35bebf51bbaf599
```

The archive contains `index.html` and byte-identical copies of `verify.py` and `README.md` from the pinned commit. The external input records are separate. The ZIP hash covers the entire file, while [research.json](research.json) also lists each member's digest.

## Verify the snapshot

Run this Python 3 check from a Git clone containing the pinned commit and the current `research.json`. It reads committed bytes directly, so local line-ending conversion cannot change the result.

```python
import hashlib
import json
import subprocess
from pathlib import Path

snapshot = json.loads(Path("research.json").read_text(encoding="utf-8"))["snapshot"]
for path, expected in snapshot["files"].items():
    ref = snapshot["commit"] + ":" + path
    data = subprocess.check_output(["git", "show", ref])
    if len(data) != expected["bytes"] or hashlib.sha256(data).hexdigest() != expected["sha256"]:
        raise SystemExit("Mismatch in " + path)
print("Verified", len(snapshot["files"]), "files")
```

The expected count is two. A successful check establishes file identity. Estimating elapsed time would require measurements of the actual motor transitions.

## Rights

The [MIT license](LICENSE.txt) applies only to the original [verify.py](verify.py) script. No license is granted here for the README, HTML demo, other documentation or metadata. The external target tables and route retain their respective terms.
