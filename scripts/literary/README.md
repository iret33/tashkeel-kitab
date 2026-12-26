# Literary Arabic diacritization for Kitab

This optional local writing tool produces copyable Arabic text with explicit vowel marks. Use the regular Kitab font for display. The OpenType-only Tashkeel Kitab distribution and its training defaults are unchanged.

## Run the prepared bundle

Extract the archive and open a terminal in the directory containing app.py. Use Python 3.12 with UTF-8 input and output.

```sh
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8765 on the same computer. Enter Arabic, select تشكيل النص and use نسخ النص to copy. The checked option uses the trained phrase dictionary. Uncheck it for Shakkelha alone. Press Ctrl+C in the terminal to stop the server. After installation, text stays on the computer.

For a UTF-8 text file, use the command below. Omit the lexicon option for the base model.

```sh
python diacritize.py shakkelha.onnx --lexicon literary.json < input.txt > output.txt
```

The model sees whitespace-separated Arabic words. Input punctuation and other text are restored in place. Each line is processed separately, with long lines grouped at word boundaries. Existing marks on a letter override its prediction. Proofread quotations, names, poetry and case endings against your chosen edition. This tool has no verified Quran mode.

## Rebuild from a checkout

Run these commands in scripts/literary with the project evaluation dependencies and requirements.txt installed. Check source terms before use. Source texts, learned dictionary and weights are excluded from Git. The source script downloads the pinned Arabic editions and verifies each checksum. Keep local datasets outside version control.

```sh
python sources.py ../../data/books
python train.py ../../data/books literary.json ../../data/reserved.json
curl -fL https://github.com/ieasybooks/tashkeel-rs/releases/download/models-v1/shakkelha_normalized_big_avg20_sigmoid.onnx -o shakkelha.onnx
cp ../../base/Kitab-Regular.woff2 .
python -m unittest
python benchmark.py shakkelha.onnx literary.json ../../data/reserved.json
python benchmark.py shakkelha.onnx literary.json ../../data/test.txt
```

Use the [Fadel test split](https://github.com/AliOsm/arabic-text-diacritization/tree/e083579c03e489936200b69d792fd426bb576743/dataset) for test.txt. Benchmark input is stripped with the project's eval_font parser, including removal of punctuation. Compare all words including final case, ignoring dagger alif. No HarfBuzz shaping is involved in neural scores.

## Sources and method

- [Shakkelha](https://github.com/AliOsm/shakkelha) normalized big averaged-20 sigmoid weights and vocabulary via [tashkeel-rs](https://github.com/ieasybooks/tashkeel-rs/tree/27b52f62b0e48b8dc2aa3f44786f85342a6dd113). The model loader verifies the ONNX checksum. See Shakkelha-MIT.
- [Nahj al-Balagha](https://github.com/WWGTX/NahjulBalaghah) sermons, letters and sayings attributed to Imam Ali. This collection does not cover every work attributed to him.
- [Al-Sahifa al-Sajjadiyya](https://github.com/OpenShiaLib/al-sahifa-al-sajjadiya) and [Mafatih al-Jinan](https://github.com/OpenShiaLib/mafatih-al-jinan), selected Arabic paragraph blocks after introductory material.
- [Seven Muallaqat](https://github.com/k3at/muallaqat) from Wikisource via k3at.
- [Diyaa app](https://github.com/alyassin900/diyaa), 27 general prayer files. Coverage of the printed Diya al-Salihin is unverified.

Training leaves pretrained weights fixed. A deterministic hash reserves roughly 10% of unique normalized passages. Exact duplicate passages are counted once. The dictionary stores consistent center-word marks for three- and five-word windows. A five-word match takes priority. A mark can change only when the neural winner has probability below 0.85 and the dictionary alternative has at least 0.08. These thresholds are experimental.

Literary scores measure agreement on a filtered subset with explicit marks, allowing unmarked long-vowel letters. Editions vary in spelling and completeness. Automated filtering cannot separate all commentary or guarantee correct labels. Related phrases can occur across splits. Overlap with the pretrained model's corpus is unknown.

## Measured results

The phrase dictionary contained 209,102 contexts. Repeating training on the same checked source files reproduced it byte for byte.

| Sample | Words | Shakkelha only | With dictionary |
|---|---:|---:|---:|
| Fadel validation | 102,479 | 94.7267% | 94.7238% |
| Fadel test | 107,291 | 94.7871% | 94.7861% |
| Reserved literary words, filtered | 14,478 | 67.30% | 69.24% |

On the Fadel test the dictionary changed 20 predictions and reduced the total correct by one. On the filtered literary sample it added 281 correct words. These measurements apply to this preprocessor. They do not measure the standalone font.
