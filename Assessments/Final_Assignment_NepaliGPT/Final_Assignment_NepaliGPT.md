# Final Assignment — NepaliGPT-mini: Teach a Small Language Model Nepali

**Related syllabus chapters:** all, mainly 6 (Artificial Neural Networks) and 7 (Deep Learning); Chapters 2, 3 and 4 return in the questions.
**Duration:** about four weeks, with four check-ins.
**Work:** individually or in groups of up to three, as the instructor sets. Every member must be able to explain all of the code.
**Status:** suggested final assignment. The instructor sets the dates, group rules and any course-mark allocation.

## Scenario

About 30 million people speak Nepali, but small open language models handle it poorly. Ask one a question in Nepali and it often answers in a mix of Nepali and Hindi, or keeps writing the question instead of answering it. Large models do better, but they need data centres.

Your task is to build **NepaliGPT-mini**. Start from a small pretrained model, **Qwen2.5-0.5B** (494 million parameters, Apache-2.0), and make it read and answer Nepali better. The whole project must fit on **one GPU with 16 GB**, such as a free Colab T4, Kaggle, or a lab PC. Then measure honestly how much better it became and where it still fails.

You will not pretrain a model from scratch, which would need thousands of GPUs and trillions of tokens. You will **fine-tune** it, and only through **LoRA** adapters that you write yourself, in two stages:

1. **Stage 1, reading:** continued language-model training on Nepali Wikipedia.
2. **Stage 2, answering:** instruction tuning on 4,002 Nepali questions with answers written by people (the Aya dataset).

## What you are given

| File | What it is |
|---|---|
| `NepaliGPT_Starter.ipynb` | The notebook: 11 parts, 9 functions you write yourself (each with a check), the runs, and questions Q0–Q11 |
| `nepaligpt_tools.py` | Data loading, model loading, mixed precision, loaders, generation, the rating sheet, charts and the checks. Do not change it |
| `requirements.txt` | Packages for your own computer. Colab and Kaggle already have them |

**The functions you write** (the libraries only load the model and the data):

| Part | Function | What it teaches |
|---|---|---|
| 1 | `tokens_per_word` | How text becomes tokens, and why Nepali costs about five times more than English |
| 2 | `memory_estimate` | Why we fine-tune with LoRA, and what fits in 16 GB |
| 4 | `pack_blocks` | Preparing data for language-model training |
| 5 | `perplexity` | Measuring a language model: next-token prediction and the shift by one |
| 6 | `LoRALinear`, `add_lora` | Low-rank adaptation: a frozen layer with a small trainable update |
| 7 | `train` | Training loop with gradient accumulation, warm-up and cosine schedule, mixed precision, clipping |
| 8 | `sft_example` | Instruction tuning: loss on the answer only |
| 9 | `sample_next_token` | Decoding: greedy, temperature and top-p sampling |

**Data** (each source is loaded by one function, already split into train, valid and test):

| Source | Size | Licence | Use |
|---|---|---|---|
| Nepali Wikipedia, November 2023 (`wikimedia/wikipedia`, `20231101.ne`) | about 23,900 articles after cleaning, 33 M characters | CC BY-SA and GFDL | Stage 1, plus a Nepali test set |
| Aya dataset, Nepali part (`CohereLabs/aya_dataset`) | 4,002 question–answer pairs | Apache-2.0 | Stage 2, plus an answer test set |
| Aya dataset, English answers | 300 texts | Apache-2.0 | Measuring what the model forgets in English |
| 30 fixed test prompts (`eval_prompts()`) | 9 categories: knowledge, writing, grammar, arithmetic, translation, format, safety, false premises and English | written for this course | Human evaluation |

## Rules

1. **Compute.** Every run must fit on one GPU with at most 16 GB. Report the GPU you used, the peak memory and the minutes of every run. The default runs need about three GPU-hours in total on a T4.
2. **Base model.** Use Qwen2.5-0.5B (`BASE_MODEL` in the tools). If you also try a second small model (`Qwen/Qwen3-0.6B-Base`, or `google/gemma-3-270m`, which needs you to accept Google's licence on Hugging Face), report it as an extension. Do not start from a model that someone else has already fine-tuned on Nepali.
3. **Your own LoRA.** The core results must use your `LoRALinear`, `add_lora` and `train`. You may compare them with a library such as `peft` as an extension.
4. **Data.** Use the given sources. If you add more Nepali data, state its source, licence and permission, and do not collect personal data. Never train on the test splits or the 30 test prompts, and never change your method after reading test answers.
5. **Reproducibility.** Keep the fixed seed (`SEED = 342`). Save every adapter and the `results.json` file. Another group must be able to repeat your numbers from your notebook.

## Tasks and check-ins

### Week 1 — Understand (notebook Parts 0–5). Check-in 1: all the checks for Parts 1, 2, 4 and 5 say Done; baseline numbers

1. Write `tokens_per_word`, `memory_estimate`, `pack_blocks` and `perplexity`.
2. Measure the tokenizer's fertility in English and in Nepali (Q1).
3. Decide what fits in 16 GB and why pretraining from scratch is out of reach (Q2).
4. Record the base model's Nepali and English perplexity and its answers (Q3, Q5).
5. Study the data: find and count five kinds of problems in the Aya data, and decide how to clean them (Q4).

### Week 2 — Stage 1 (Parts 6–7). Check-in 2: LoRA works; the Stage 1 adapter is saved; the before/after table

1. Write `LoRALinear`, `add_lora` and `train`.
2. Run Stage 1 (about 3.3 M tokens, about 30 minutes on a T4). Plot the loss and the validation perplexity, and measure peak memory.
3. Explain the gap between the estimated and the measured memory, and the forgetting in English (Q6, Q7).

### Week 3 — Stage 2 and decoding (Parts 8–9). Check-in 3: the Stage 2 adapter; your experiment plan, with its hypothesis

1. Write `sft_example` and `sample_next_token`.
2. Run Stage 2 on top of Stage 1 (`stage1_sft`), and Stage 2 alone (`sft_only`).
3. Compare greedy and sampled answers, and connect decoding to search (Q8, Q9).
4. Write down your **one-variable experiment** and its hypothesis **before** you run it. Choose one of:
   - the LoRA rank;
   - the target layers;
   - the learning rate;
   - more Stage 1 data;
   - your data cleaning;
   - no answer-only masking;
   - an extension you propose and the instructor approves.

### Week 4 — Evaluate and report (Parts 10–11). Final submission

1. Run your experiment. Collect the answers of at least four systems on the 30 test prompts: base, stage1_sft, sft_only, and your variant.
2. Do the **blind human evaluation**. At least two raters score every answer with the rating sheet, and the raters must not see the system names. Report the mean scores per system and per category, and how often the raters agreed.
3. Make one results table (Q10), and write the error analysis and the model card (Q11).
4. Prepare a live demo for the viva.

## Deliverables

1. **The notebook** (`.ipynb`). Every check must say Done, all outputs must be visible, and every question must be answered in its cell.
2. **`results.json`** and the filled-in **rating sheet** (CSV), together with the key file.
3. **The adapters** of `stage1`, `stage1_sft`, `sft_only` and your experiment, with the `adapter.pt` and `adapter.json` files. Each adapter is about 34 MB; share a link if the files are too large to upload.
4. **The report**, about 6–8 pages, following the structure in `Course_Project_Guide.md`. It must contain:
   - the results table;
   - the loss charts;
   - the data-cleaning decisions with counts;
   - the experiment with its hypothesis and result;
   - at least **five** analysed failures, each with the prompt, the answer, why it is wrong and a likely cause;
   - the limitations;
   - a contribution statement.
5. **`MODEL_CARD.md`**, following the template below.

## Suggested marking guide (100 task points)

| Criterion | Strong evidence | Points |
|---|---|---:|
| Core implementations | All nine functions are correct, pass their checks, and are readable and written by you | 25 |
| Data work | Problems found and counted, cleaning justified and applied only to train, no leakage | 10 |
| Training runs | Stage 1 and both Stage 2 runs complete, reproducible, with charts, memory and time recorded | 15 |
| Evaluation | Perplexities on all test sets, blind human evaluation with two raters, rater agreement, one table | 20 |
| Experiment | Hypothesis written before the run, one variable changed, result and interpretation honest | 10 |
| Analysis and responsibility | Five failures analysed, forgetting discussed, limitations, model card with licences and risks | 10 |
| Viva | Every member explains the code, the results and one design choice of their own | 10 |

These are task points for feedback. They do not change the official CMP 342 assessment scheme. The practical evaluation categories in the syllabus are the lab/project report, the practical exam/project work and the viva.

**What earns marks and what does not:** A model that gets worse but is measured and explained honestly earns more than good-looking answers with no evidence. Perplexity alone is not enough: it measures prediction, not helpfulness.

## Model card template (`MODEL_CARD.md`)

```markdown
# NepaliGPT-mini (group name)

## Model
Base model, what was trained (LoRA rank, targets, trainable parameters), the two stages, steps and tokens.

## Intended use
What it is for (a course project, studying Nepali language modelling), who may use it.

## Not intended for
For example: medical, legal or financial advice; facts without checking; anything about real people.

## Training data
Each source with its link, size, licence and your cleaning.

## Evaluation
Your results table: perplexities, human scores per category, number of raters and their agreement.

## Known failures and risks
At least three, with examples (hallucinated facts, false premises, Hindi drift, unsafe advice, ...).

## Environmental cost
GPU type, GPU-hours of all runs together.

## Licences and credits
Qwen2.5 (Apache-2.0), Wikipedia (CC BY-SA and GFDL), Aya (Apache-2.0). What you changed.
```

## Viva: sample questions

1. Point to the line in `LoRALinear.forward` that makes the new model start exactly where the old one was. Why does that matter?
2. Your Nepali perplexity is lower than the English one for the base model. Is the base model better at Nepali?
3. Where in `train` does gradient accumulation happen? What changes if you forget `optimizer.zero_grad()`?
4. Why is the prompt masked with −100 in Stage 2? Show it in `sft_example`.
5. Greedy decoding and beam search: which search algorithms of Chapter 3 are they?
6. Your model answered a false-premise question as if it were true. Why do language models do this? Relate it to the knowledge representation of Chapter 4: where is a "fact" stored in a neural network?
7. Is your chatbot an agent in the sense of Chapter 2? Give its PEAS. What would it need to become a learning agent?
8. Why is 8 billion parameters too much for 16 GB, even with LoRA?

## Practical tips

- **Out of memory:** use smaller batches with a larger `accum` (2 and 8, or 1 and 16), keep `enable_checkpointing`, and restart the runtime before a new run.
- **Colab disconnects:** save after every run (`save_adapter`). To continue, use `load_base()`, then `add_lora(...)` with the same settings, then `load_adapter(...)`.
- **The loss is NaN on a T4:** lower the learning rate to 1e-4. Check that LoRA's A and B are in float32.
- **It is slow:** check that the GPU is used (`device_of(model)`). The first run also downloads the model, about 1 GB.

## References

- Vaswani et al. (2017). *Attention Is All You Need.* NeurIPS.
- Hu et al. (2021). *LoRA: Low-Rank Adaptation of Large Language Models.* arXiv:2106.09685.
- Dettmers et al. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs.* arXiv:2305.14314.
- Holtzman et al. (2020). *The Curious Case of Neural Text Degeneration* (top-p sampling). ICLR.
- Singh et al. (2024). *Aya Dataset: An Open-Access Collection for Multilingual Instruction Tuning.* arXiv:2402.06619.
- Qwen Team (2024). *Qwen2.5 Technical Report.* arXiv:2412.15115.

## Academic integrity and use of tools

Submit only work you can explain. Cite any code and material you adapted. This assignment is about language models, so the rules on AI assistants matter here. Follow the instructor's disclosure rules, and say in the report which tool you used, for what, and how you checked its output. In the viva you must be able to write any of the nine functions again on paper.
