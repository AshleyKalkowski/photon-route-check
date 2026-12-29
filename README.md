# Does the same wave-plate order work after calibration?

**Ashley Kalkowski with Codex**

This small Python check compares three ways to visit 36 settings in a two-qubit polarization experiment. It uses publicly recorded target angles. The published route cuts modeled angular travel by **43.75%** on the nominal table. Applying the same row order to the calibrated table increases travel by **5.43%**. A simple nearest-neighbor rule cuts travel by **36.50%** on that calibrated table.

The comparison concerns degrees of movement. The records contain no start and stop times for each motor transition, so the results cannot tell us how many seconds an experiment would save.

## Quick start

Use Python 3.9 or newer. No extra packages or accounts are required. Save [verify.py](verify.py), open a terminal in its folder and run

```sh
python verify.py --fetch
```

On Windows you can use `py` in place of `python`. On macOS or Linux you might need `python3`. The opt-in flag reads three small files from the pinned GitHub links below into memory. It saves no downloads and sends no local data. The script checks each file's SHA-256 against its expected value before using it.

## Expected output

```text
Modeled degrees per closed block
Dataset               Ordinary         Published           Nearest
Nominal        1800.0000000000   1012.5000000000   1260.0000000000
Calibrated     2805.6005464319   2957.9139782466   1781.6805639509
```

Lower scores mean less modeled travel. The script evaluates all 38 nominal blocks and all 18 calibrated blocks. Within each dataset every block produced the same three scores. Each displayed number is the cost of **one closed block**, with a return from the last setting to the first added to every order. The repeated blocks use the same angle patterns, so they do not constitute 56 independent hardware comparisons.

## Offline use

Download these three original files and keep their bytes unchanged. Use the raw downloads to avoid line-ending changes.

1. [CaseErefv3.json](https://raw.githubusercontent.com/RobStarek/mda-tomo/f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment/CaseErefv3.json) contains the nominal targets.
2. [CaseEv4test.json](https://raw.githubusercontent.com/RobStarek/mda-tomo/f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment/CaseEv4test.json) contains the calibrated targets.
3. [2q_6s.sol](https://raw.githubusercontent.com/rhosak/tomo-tsp/71b6a94f7041787b0a216d751c63db7ea8b6bc3e/2q_6s.sol) contains the published 36-row permutation.

With all three files in the current directory, run `python verify.py`. You can also supply three paths in the order shown.

```sh
python verify.py CaseErefv3.json CaseEv4test.json 2q_6s.sol
```

Without `--fetch` the program uses only local files. A hash mismatch means the input differs from the pinned raw file. Check the order of the paths and download a fresh copy if necessary.

## What the calculation does

The [original reconstruction script](https://github.com/RobStarek/mda-tomo/blob/f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment/reconstruct_test.py#L18-L42) groups the readings into 36 consecutive rows per tomogram. The verifier checks that all 2,016 reading indices agree with the target records. It uses the four angle columns at zero-based indices 6 through 9 of `MTDF.MTable`. Every block must have 36 distinct targets and constant remaining settings. The calibrated file also contains nominal lookup tables, so selecting the actual target rows matters. Photon counts do not enter the travel calculation.

For each step, subtract the two sets of four angles, take absolute values and keep the largest change. For example, if the four motors move 5°, 20°, 0° and 10°, that step costs 20°. Sum all 36 steps including the return. This models equal-speed parallel motion with the stated angles and no wrap-around. It excludes acceleration, settling, communication delays and exposure time.

* **Ordinary** follows the rows in their recorded order.
* **Published** uses the same public permutation of rows 0 through 35 for both tables. This tests how well a nominal order transfers to different targets.
* **Nearest** starts at row 0, visits the closest remaining target and chooses the lower original row number on ties. It uses decimal arithmetic on the recorded numbers. It makes no claim to global optimality.

The alternative orders are calculations on the same target rows. The public records do not show the experiment running those alternative orders. The practical lesson is to rescore a proposed order against the instrument's own calibrated table.

## Sources

* Robert Stárek, Martin Bielak and Miroslav Ježek, [Measurement-device agnostic quantum tomography — data and code](https://doi.org/10.5281/zenodo.17302724), [research article](https://doi.org/10.1088/2058-9565/ae1320). The two experimental records come from [this repository snapshot](https://github.com/RobStarek/mda-tomo/tree/f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment).
* Radim Hošák, Robert Stárek and Miroslav Ježek, [Optics Express 26, 32878–32887 (2018)](https://doi.org/10.1364/OE.26.032878), [public route and notebook](https://github.com/rhosak/tomo-tsp/tree/71b6a94f7041787b0a216d751c63db7ea8b6bc3e). The calibrated replay and nearest-neighbor comparison here are separate from their published results.

## Citation and reuse

[Provenance](PROVENANCE.md) · [File hashes and evidence](research.json) · [Citation](CITATION.cff)

[Research article](https://ashleykalkowski.com/research/photonic-routes/) · [Download the version 1.0 demo](https://ashleykalkowski.com/demos/photon-route-check-1.0.zip)

The [MIT license](LICENSE.txt) applies only to the original [verify.py](verify.py) script. No license is granted here for the README, HTML demo, other documentation or metadata. The external target tables and route retain their respective terms.
