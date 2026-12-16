# What counts as a real-world test?

A real object, sound, photograph, scene or robot must be part of the input. A reconstruction may be an output. Link the original media or the team’s report. Include what the model received, what it returned, what the answer was, and which parts are unknown.

[Send a link](https://github.com/cyanseek/awesome-ai-in-the-wild/issues/new?template=case.yml). No code required. Independent misses, corrections and original-language sources are especially valuable.

## Evidence

- **Demo** covers a published example. Attribute the result to its creator.
- **Self-report** means that a poster described a result without sufficient raw evidence. Link the traceable record and spell out what is missing.
- **Mixed results** pairs a claim with a miss, a retest or a relevant limitation. Follow-up conditions may differ.
- **Study** links a documented experiment or field report.
- **Benchmark** links a scored task suite. Keep units, trial counts, dates and model versions visible.

A post, its translation and a repost count as one source chain. Separate voice from video, a shortlist from open search, and partial credit from full success. Report the product if the underlying model is unknown. Don't assume personal text, an address or a password is safe to publish. Use consented, non-sensitive examples. No reuploads, staged scenes passed off as tests or promotional referrals.

## Edit the catalogue

Use Python 3.10 or newer. Edit `data/cases.json` with a stable lowercase ID, categories and evidence labels as in adjacent records. Write concise English and Chinese summaries. Include permanent HTTPS links and optional timestamps in `more`. Set the date in `tools/build.py` when updating the catalogue. Run the following from the repository root.

~~~sh
python tools/build.py
python tools/build.py --check
python tools/search.py --kind mixed --json
python -m http.server 8000 --directory docs
~~~

Check both `/` and `/zh/` on localhost. Submit the source changes and generated pages together. The catalogue links to third parties. This project does not license their footage.

### Optional link previews

The maintainer can regenerate the 1200 × 630 summary cards using Node.js, Chrome and a font with Chinese glyphs. Run the commands below from the checkout. The script renders only the catalogue text, checks the QR code in each image, and writes a manifest of source and image hashes. It does not load external footage. A case works without a preview. When its text changes, the build omits the older image until it has been regenerated.

~~~sh
npm install --no-save --package-lock=false --ignore-scripts playwright-core@1.66.0 qrcode@1.5.4 pngjs@7.0.0 jsqr@1.4.0
node tools/cards.cjs
python tools/build.py
~~~

## 中文投稿

直接[提交原始链接](https://github.com/cyanseek/awesome-ai-in-the-wild/issues/new?template=case.yml)，写明模型或产品、输入条件、实际答案和结果。欢迎失败样本、原作者更正及独立复测。注明是否有候选列表、工具和先验提示。转载和译文不重复计次。不接收泄露隐私的内容，也请勿搬运原片。
