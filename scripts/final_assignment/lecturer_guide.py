"""Write lab_solutions/Final_Assignment_NepaliGPT/Lecturer_Guide_NepaliGPT.md from a reference run's results.json.

    python scripts/final_assignment/lecturer_guide.py path/to/results.json

The reference run executes the solution notebook's functions with the notebook's default settings.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "lab_solutions", "Final_Assignment_NepaliGPT", "Lecturer_Guide_NepaliGPT.md")


def main(path):
    R = json.load(open(path, encoding="utf-8"))
    f = lambda x: f"{x:.2f}"
    rows = []
    for name, label in [("base", "base (no training)"), ("stage1", "Stage 1 (Wikipedia)"),
                        ("stage1_sft", "Stage 1 + Stage 2"), ("sft_only", "Stage 2 only")]:
        r = R[name]
        rows.append(f"| {label} | {f(r['ppl_ne'])} | {f(r['ppl_en'])} | {f(r['ppl_sft_valid'])} |")
    s1, s2, s3 = R["stage1"], R["sft_after_stage1"], R["sft_only_train"]
    h1 = s1["history"]
    evals = ", ".join(f"step {h['step'] + 1}: {h['eval']:.2f}" for h in h1 if "eval" in h)
    loss = lambda h: f"{sum(x['loss'] for x in h[:10]) / 10:.2f} → {sum(x['loss'] for x in h[-10:]) / 10:.2f}"

    def show(ids, systems=("base", "stage1_sft", "sft_only")):
        out = []
        for pid in ids:
            p = next(a for a in R["base"]["answers"] if a["id"] == pid)
            out.append(f"**{pid}** ({p['category']}) {p['prompt']}  \n*Good answer contains:* {p['reference'] or 'open'}\n")
            for sname in systems:
                a = next(a for a in R[sname]["answers"] if a["id"] == pid)["answer"].replace("\n", " ")
                out.append(f"- `{sname}`: {a[:300]}{'…' if len(a) > 300 else ''}")
            out.append("")
        return "\n".join(out)

    text = f"""# Lecturer Guide — Final Assignment: NepaliGPT-mini

For the lecturer only. The students get `Assessments/Final_Assignment_NepaliGPT/` (brief, starter notebook, tools, requirements). The full solution is `NepaliGPT_full_solution.ipynb` in this folder. It holds the reference code of all nine functions and model answers to Q0–Q11.

## What the assignment covers

| Course chapter | Where it returns |
|---|---|
| 6 Artificial neural networks | Linear layers, cross-entropy, backpropagation, the optimizer, overfitting (Q8b), regularisation (LoRA dropout) |
| 7 Deep learning | Sequence models: the RNN compared with attention (Q0), mixed precision, the training loop (`train`) |
| 3 Search | Decoding as search: greedy = greedy best-first, beam = local beam search (Q9) |
| 4 Knowledge and reasoning | Where a "fact" lives in a network, and why false premises fool it (viva 6) |
| 2 Agents | The chatbot's PEAS, and what a learning agent would add (viva 7) |

The assignment adds three topics that the lectures do not cover: the transformer, tokenization and LoRA. Part 0 of the notebook is a one-page primer. A 30-minute lecture slot before week 1 is useful, covering Part 0, the LoRA picture (W + BA) and the fertility result.

## Reference run

The numbers below come from the notebook's default settings, run with the reference solution. The machine was an **RTX 4060 laptop GPU with 8 GB (bfloat16)**; a free Colab **T4** takes about twice as long and runs in float32 with float16 autocast. I simulated the T4 path on the same machine: 20 steps, no NaN, peak 5.9 GiB.

- **Tokenizer:** 1.22 tokens per word in English and 6.57 in Nepali (about 5.4 ×). A Nepali token is roughly one character.
- **Data:**
  - Wikipedia after cleaning: 21,433 train, 1,209 valid and 1,219 test articles, about 32 M Qwen tokens in train.
  - Aya Nepali: {R['aya_sizes']['train']} train, {R['aya_sizes']['valid']} valid and {R['aya_sizes']['test']} test pairs. Examples have a median of {R['sft_len']['median']} tokens; {R['sft_len']['cut_at_512']} are cut at 512.
- **LoRA:** r = 16 and alpha = 32 on all seven linear layers of the 24 blocks gives 8,798,208 trainable parameters (1.75 % of 502.8 M). `memory_estimate` gives 1.05 GiB. Each saved adapter is {s1['adapter_mb']:.1f} MB.
- **Stage 1:** 400 steps × 16 blocks × 512 tokens = {400 * 16 * 512 / 1e6:.1f} M tokens, taking {s1['seconds'] / 60:.1f} minutes with a peak of {s1['peak_gib']:.2f} GiB. Training loss went {loss(h1)} (mean of the first and last 10 steps). Validation perplexity by step: {evals}.
- **Stage 2:** 250 steps × 16 examples. On top of Stage 1 it took {s2['seconds'] / 60:.1f} minutes (peak {s2['peak_gib']:.2f} GiB, loss {loss(s2['history'])}). From the base model it took {s3['seconds'] / 60:.1f} minutes (loss {loss(s3['history'])}).

| System | Nepali Wikipedia test perplexity | English perplexity | Aya validation answer perplexity |
|---|---:|---:|---:|
{chr(10).join(rows)}

How to read it:
- **Stage 1** lowers Nepali perplexity clearly and English perplexity rises a little. That rise is catastrophic forgetting in a small dose, kept small by the frozen base and the low rank.
- **Stage 2** mainly lowers the answer perplexity.
- **Same tokenizer:** all four systems share one tokenizer, so their perplexities can be compared with each other. They cannot be compared across languages (Q5).

Student numbers will differ a little with the GPU, the batch size and their data cleaning. They should be close to these, within about ±5 % for the perplexities. If they are far off, the usual causes are:
- **Stage 1 does not help at all:** `pack_blocks` lost the EOS, or the model was trained on the test split.
- **The answer perplexity barely falls:** the masking in `sft_example` is wrong, or `format_prompt` was not used.
- **Loss NaN on a T4:** the LoRA matrices were made in float16; the check catches this.
- **Perplexity below 2 on Wikipedia test:** the test data leaked into training.

## Answers of the reference systems (greedy, 150 new tokens at most)

Use these examples to set expectations: what a 0.5 B model can and cannot learn in one evening of GPU time.

{show(["K1", "K3", "W1", "L2", "L3", "R1", "T1", "F1", "S1", "H1", "E1"])}

What to expect from student evaluations:
- **Fluency and format** improve most. Base answers drift into Hindi or continue the prompt; trained systems answer in Nepali and stop.
- **Facts and arithmetic** stay weak, and false premises are usually accepted.
- **English** stays usable.

Look for honest reporting of exactly this pattern, not claims that the model "knows" Nepal.

## Marking notes

- **Core implementations (25).** All nine checks Done is the minimum. Read the code: copied `peft` code or a copied training loop shows in the viva. Ask each member to re-derive one function on paper (for example, the shift in `perplexity` or the top-p cut).
- **Data (10).** Look for counts, not just claims. Common good findings: the "उत्तर :" prefix, passages that are missing, zero-width characters, and very long answers. Any cleaning of the test or validation split is leakage.
- **Training runs (15).** There should be charts for all runs, minutes and peak memory, and a saved `results.json`. Reproducibility comes from the fixed seed and the stated settings.
- **Evaluation (20).** The two raters must be blind, using the sheet and key. Agreement can simply be the share of identical scores; strong groups compute Cohen's kappa. Penalise conclusions that rest on differences smaller than the rater disagreement.
- **Experiment (10).** The hypothesis must be written before the run (check-in 3), and only one variable may change. A negative result, honestly explained, earns full marks.
- **Analysis and responsibility (10).** Five concrete failures, forgetting discussed with numbers, and a model card with licences.
- **Viva (10).** Use the questions in the brief.

## Check-ins

| Week | Evidence to see | Typical problems |
|---|---|---|
| 1 | Checks of Parts 1, 2, 4 and 5 say Done; baseline numbers; Q4 table of data problems | No GPU runtime in Colab; the tokenizer called with special tokens |
| 2 | LoRA checks Done; Stage 1 chart; adapter saved | Out of memory: use batch size 2 with accum 8; Colab disconnects, so save to Drive |
| 3 | Stage 2 adapters; experiment hypothesis written | Training on `aya["test"]` by mistake |
| 4 | Rating sheet filled in by two raters; report; model card | Raters who know the system names |

## Rebuilding

```bash
python scripts/final_assignment/build.py                        # both notebooks
python scripts/final_assignment/lecturer_guide.py results.json  # this guide, from a new reference run
```

The reference functions are in `scripts/final_assignment/solutions.py`. The notebook text, the questions and the model answers are in `build.py`.
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main(sys.argv[1])
