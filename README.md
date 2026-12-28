# Apple leaf lock

A leaf-disease app that has to earn the right to answer. Working proof of concept for the final stage of the NeuraViz AI Challenge 2026-27.

- `web/` the demo. Serve it with any static server: `cd web && python3 -m http.server`. Everything runs in the browser.
- `analysis/test_plan.md`, `analysis/test_plan_2.md` the tests and pass marks, committed before each run.
- `analysis/gate.py` the photo gate, `analysis/test_new_place.py` tests 1 and 2, `analysis/simulate_district.py` test 3, `analysis/ablation_same_labels.py` the same-labels control (added after seeing the results).
- `analysis/test_plan_3.md`, `analysis/simulate_two_photo_rule.py` the final rule on new photo orders, `analysis/strict_groups.py` the stricter duplicate check. The "independent review" named in that plan was done by a separate AI agent.
- `analysis/test_plan_4.md`, `analysis/simulate_by_disease.py` opening disease by disease, the rule the demo now uses. `analysis/check_demo_rules.py` checks that the demo and the analysis code make the same decisions (needs Node).
- `analysis/out/` result files. Every number in the report is read from them.
- `test_web.py` headless check that the page runs and matches Python.

Photos: only Kashmir photos (Yatoo and Sharma 2024, CC BY 4.0, cropped and resized) are included. AppleLeaf9, Plant Pathology 2020 and PlantVillage were used for training or testing and are not redistributed; `analysis/extract_stage4.py` shows how the features were made.
To re-run the numbers without any photos: `cd analysis && pip install numpy scipy scikit-learn && python3 test_new_place.py` (about 2 minutes on 4 cores), then `python3 simulate_two_photo_rule.py us30`. The image features are in `analysis/stage3_out` and `analysis/out`. `extract_stage4.py`, `export_web.py`, `export_samples.py` and `parity_int8.py` need the original photos.
Model: DINOv2-small (Meta, Apache 2.0), int8 ONNX export by onnx-community. Runtime: onnxruntime-web (MIT). Code: MIT.
