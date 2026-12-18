"""Build the NepaliGPT-mini notebooks: the starter for students and the full solution for the lecturer.

    python scripts/final_assignment/build.py

Writes Assessments/Final_Assignment_NepaliGPT/NepaliGPT_Starter.ipynb and
lab_solutions/Final_Assignment_NepaliGPT/NepaliGPT_full_solution.ipynb. Both use nepaligpt_tools.py.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import solutions  # noqa: E402

STARTER = os.path.join(ROOT, "Assessments", "Final_Assignment_NepaliGPT", "NepaliGPT_Starter.ipynb")
SOLUTION = os.path.join(ROOT, "lab_solutions", "Final_Assignment_NepaliGPT", "NepaliGPT_full_solution.ipynb")


def stub(src):
    """Keep the def/class lines and the docstrings, replace each body by 'raise NotImplementedError'."""
    lines, out, i = src.strip("\n").split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"\s*(def |class |@)", line):
            out.append(line)
            i += 1
            if line.lstrip().startswith("@"):
                continue
            indent = " " * (len(line) - len(line.lstrip()) + 4)
            if i < len(lines) and lines[i].strip().startswith('"""'):  # copy the docstring
                first = lines[i].strip()
                out.append(lines[i])
                i += 1
                if not (len(first) > 6 and first.endswith('"""')):  # a docstring over several lines
                    while True:
                        out.append(lines[i])
                        i += 1
                        if lines[i - 1].strip().endswith('"""'):
                            break
            if line.lstrip().startswith("class "):
                out.append("")
                continue
            if "def __init__" in line:
                out.append(indent + "super().__init__()")
            out.append(indent + "# write your code here")
            out.append(indent + "raise NotImplementedError")
            out.append("")
            # skip the body
            base = len(line) - len(line.lstrip())
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > base):
                i += 1
        else:
            i += 1
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out)


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text.strip("\n")}


def task(part, name, imports, check, solution):
    """A cell where the student writes one whole function, then the given check runs."""
    src = getattr(solutions, name.upper()) if isinstance(name, str) else name
    body = src.strip("\n") if solution else stub(src)
    return code(f"# {part}: write {solution_name(src)}. Then run this cell.\n{imports}\n\n\n{body}\n\n\n"
                f"{check}  # given: checks your code")


def solution_name(src):
    m = re.search(r"^(?:def|class) (\w+)", src, re.M)
    return m.group(1)


def hints(*items):
    return md("\n\n".join(f"<details>\n<summary><b>Hint {k}</b></summary>\n\n{h}\n\n</details>" for k, h in enumerate(items, 1)))


def answer(q, solution, model_answer):
    cells = [md(q + "\n\n*Your answer:*")]
    if solution:
        cells.append(md("> **Model answer (lecturer).** " + model_answer.strip()))
    return cells


def cells(solution):
    C = []
    add = C.append
    T = lambda part, name, check, imports="import torch\nfrom torch import nn": add(task(part, name, imports, check, solution))

    add(md("""
# Final assignment: NepaliGPT-mini

**CMP 342 Artificial Intelligence and Neural Network** · BE Software Engineering, NCIT · about four weeks

You take a small pretrained language model, **Qwen2.5-0.5B** (494 million parameters, Apache-2.0), and teach it Nepali on **one GPU with 16 GB**: first by reading Nepali Wikipedia, then by practising answers to Nepali questions written by people. You do not train a model from zero: that would need thousands of GPUs. You **fine-tune**, and only a small part of it, with **LoRA**, a method you write yourself.

You write the important parts by hand: how text becomes tokens, how a frozen layer gets a small trainable update, how the training loop works, how to measure a language model, and how it picks its next word. The libraries only load the model and the data.

The brief, the deliverables and the marking are in `Final_Assignment_NepaliGPT.md`.
"""))
    if solution:
        add(md("> **Lecturer copy.** Every function is filled in with the reference solution, and model answers follow the questions. The numbers in the lecturer guide come from running this notebook on an RTX 4060 (8 GB)."))
    add(md("""
### How this notebook works

1. Each part explains a method, with **steps** and a small **exam trace** worked by hand.
2. You write the **whole function** in the code cell. Only the name and the docstring are given.
3. Run the cell. The last line checks your function on small examples:
   - **Done**: everything is right,
   - **Not yet**: the first thing that is wrong, in plain words,
   - **TODO**: the function is not written yet.
4. Only when all checks say Done do you run the real model. The **runs** are marked *GPU*.
5. Answer the questions (**Q**) in the markdown cells under them. They are marked and asked in the viva.

**Hardware.** One GPU with 16 GB is enough: Google Colab (free T4), Kaggle (T4 or P100), or your own (RTX 3060 12 GB and up; 8 GB works with smaller batches). Choose *Runtime → Change runtime type → T4 GPU* in Colab. All runs together take about three hours of GPU time on a T4. Colab stops idle sessions: **save your adapters** after every run (the notebook shows how) and keep them on Google Drive.
"""))
    add(md("""
## Start

Run the next cell once. It loads the data tools, the checks and the helpers from `nepaligpt_tools.py`, which must be in the same folder as this notebook (in Colab: the folder symbol on the left, then upload).
"""))
    add(code("""
# given
# In Colab the packages are already there. On your own computer: pip install -r requirements.txt
try:
    from nepaligpt_tools import *

    print("Ready.", "GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none (the checks work, the runs need a GPU)")
except ModuleNotFoundError as error:
    if error.name != "nepaligpt_tools":
        raise
    print("Put the file nepaligpt_tools.py into the same folder as this notebook, then run this cell again.")
"""))
    add(code("""
# given: where your results go. In Colab you can keep them on Google Drive:
#   from google.colab import drive; drive.mount("/content/drive"); OUT = "/content/drive/MyDrive/nepaligpt"
import os

OUT = "nepaligpt_runs"
os.makedirs(OUT, exist_ok=True)
RESULTS = {}  # every number you report goes in here; the last cell saves it
"""))

    # ---------------------------------------------------------------- Part 0: primer
    add(md("""
---
## Part 0: What a GPT is (read first)

A **language model** gives, for a text so far, a probability for every possible next **token** (a piece of a word). A GPT ("generative pretrained transformer") writes text by doing this again and again: predict, pick one token, add it, predict again.

**The network** (a decoder-only transformer, the same shape in GPT, Llama and Qwen):

1. **Embedding**: every token id becomes a vector of 896 numbers (in Qwen2.5-0.5B).
2. **24 blocks**, each with
   - **self-attention**: every position looks at all earlier positions and takes what it needs. The weights `q_proj`, `k_proj`, `v_proj` make a *query*, a *key* and a *value* for each token; `o_proj` mixes the result back. Unlike the RNN of Chapter 7, which passes one hidden state step by step, attention reaches any earlier token in one step.
   - an **MLP** (`gate_proj`, `up_proj`, `down_proj`): a two-layer network applied to every position, like the networks of Chapter 6.
   - residual connections and normalisation, so that 24 blocks can still be trained.
3. **lm_head**: one linear layer from 896 numbers to 151 936 scores, one per token in the vocabulary. Softmax turns them into probabilities.

**Training** is ordinary supervised learning with cross-entropy: at every position the target is the *next* token of the real text. **Pretraining** did this on trillions of tokens (mostly English and Chinese). **Fine-tuning** continues it on our data.

**Exam trace.** The text "म घर जान्छु" is the tokens t1 t2 t3 t4. The model reads t1 and must predict t2; reads t1 t2 and must predict t3; reads t1 t2 t3 and must predict t4. One sequence of 4 tokens gives 3 training examples, all computed in one forward pass (attention is *causal*: position t cannot see later positions).
"""))
    C += answer("**Q0 · connect.** Name the two things that make a transformer block different from the networks of Chapter 6, and one reason why attention handles long texts better than the RNN of Chapter 7.", solution,
                "Self-attention (each position takes a weighted mix of earlier positions, the weights computed from the data) and the residual connections with normalisation around every sub-layer. The MLP part is the same idea as Chapter 6. An RNN must carry everything through one hidden state, step by step, so early information fades (vanishing gradients) and the steps cannot run in parallel; attention connects any two positions in one step, and all positions are computed at once.")

    # ---------------------------------------------------------------- Part 1: tokens
    add(md("""
---
## Part 1: Tokens, and the cost of Nepali (week 1)

The model never sees letters, only token ids. Its tokenizer (byte-level BPE, 151 643 tokens) was built mostly from English and Chinese text, so common English words are one token each. How does it cut Nepali?

**Fertility** = tokens per word. **The steps**

1. For every text: count its tokens, **without** special tokens (`tokenizer(text, add_special_tokens=False)["input_ids"]`), and its words (`text.split()`).
2. Fertility = all tokens / all words (not the mean of the per-text ratios).

*Exam trace*: a tokenizer that makes one token per character, texts "ab cd" and "efg": 5 + 3 = 8 tokens (the space counts), 2 + 1 = 3 words, fertility 8 / 3 = 2.67.
"""))
    T("Part 1", "tokens_per_word", "check_tokens_per_word(tokens_per_word)", imports="# no imports needed")
    add(hints("Two sums with `for t in texts`, then one division.",
              "`tokens = sum(len(tokenizer(t, add_special_tokens=False)[\"input_ids\"]) for t in texts)`"))
    add(md("**Run (CPU is fine).** The same 12 sentences in English and in Nepali (`PARALLEL`), with the Qwen tokenizer. It downloads only the tokenizer (a few MB)."))
    add(code("""
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained(BASE_MODEL)
english, nepali = [e for e, _ in PARALLEL], [n for _, n in PARALLEL]
RESULTS["fertility_en"] = tokens_per_word(tok, english)
RESULTS["fertility_ne"] = tokens_per_word(tok, nepali)
print(f"English {RESULTS['fertility_en']:.2f} tokens/word, Nepali {RESULTS['fertility_ne']:.2f} tokens/word")
print([tok.decode([t]) for t in tok(nepali[2], add_special_tokens=False)["input_ids"]])
"""))
    C += answer("**Q1 · explain.** How many times more tokens does a Nepali sentence need than the same sentence in English? Look at the printed pieces: what are they? Give three consequences for a Nepali user of this model (think of the context length of 32 768 tokens, the speed, and the price of an API that charges per token).", solution,
                "About 6.6 / 1.2 ≈ 5.4 times. The pieces are mostly single Devanagari characters or even parts of one character (UTF-8 bytes; a Devanagari character takes 3 bytes), so the tokenizer has hardly any whole Nepali words. Consequences: the same context window holds about five times less Nepali text; generation is about five times slower per word, as one token is one forward pass; an API charging per token costs about five times more; and the model must learn spelling at the byte level, which wastes capacity. A fix would be a tokenizer extended with Nepali tokens (then the new embeddings must be trained), which is beyond this assignment.")

    # ---------------------------------------------------------------- Part 2: memory
    add(md("""
---
## Part 2: Why we can only fine-tune, and only a little (week 1)

Training with the Adam optimizer keeps four numbers for every **trainable** parameter: the weight, its gradient, and Adam's two running averages *m* and *v*, all in 32-bit floats: **16 bytes per trainable parameter**. A **frozen** parameter only needs its weight: 2 bytes in bfloat16.

**The steps**

1. bytes = n_frozen × weight_bytes + n_trainable × 16.
2. GiB = bytes / 2^30.

This leaves out the **activations** (the numbers stored in the forward pass for the backward pass); you will measure those in Part 7.

*Exam trace*: full fine-tuning of Qwen2.5-0.5B: all 494 M parameters trainable: 494 M × 16 = 7.9 GB = 7.4 GiB. With LoRA (Part 6), about 9 M trainable: 494 M × 2 + 9 M × 16 ≈ 1.1 GB.
"""))
    T("Part 2", "memory_estimate", "check_memory_estimate(memory_estimate)", imports="# no imports needed")
    add(code("""
for name, n in [("Qwen2.5-0.5B", 494e6), ("Qwen2.5-1.5B", 1.54e9), ("Llama-3.1-8B", 8.0e9)]:
    full = memory_estimate(n_trainable=n, n_frozen=0)
    lora = memory_estimate(n_trainable=n * 0.018, n_frozen=n)
    print(f"{name:14s} full fine-tuning {full:6.1f} GiB   LoRA {lora:5.1f} GiB")
"""))
    C += answer("**Q2 · decide.** Which of the three models can you fully fine-tune on a 16 GB GPU, and which with LoRA? Why does a model of 8 billion parameters not fit even with LoRA in bfloat16 (what would you need: look up *QLoRA*)? Why is pretraining a Nepali model from zero not possible for us, even for 0.5 B parameters (think of how many tokens it was pretrained on)?", solution,
                "Full fine-tuning: only 0.5B (7.4 GiB + activations); 1.5B needs about 23 GiB and 8B about 119 GiB. With LoRA: 0.5B (≈1 GiB) and 1.5B (≈3.3 GiB) fit; 8B needs ≈16.5 GiB for the frozen bfloat16 weights alone, more than the card, before any activations. QLoRA stores the frozen weights in 4 bits (0.5 byte per parameter, ≈4 GiB for 8B) and keeps LoRA in 16/32 bits, so 8B fits. Pretraining from zero: Qwen2.5 saw about 18 trillion tokens; at about 4000 tokens per second on our GPU that would take over a hundred thousand years. And Nepali Wikipedia has only about 30 M tokens, far too little for a model to learn a language from zero.")

    # ---------------------------------------------------------------- Part 3: baseline
    add(md("""
---
## Part 3: The model before we teach it (week 1) · *GPU*

Load the model and ask it a few questions. `generate` puts every instruction into the same prompt format that we will train on later:
"""))
    add(code("""
print(format_prompt("नेपालको राजधानी कहाँ हो?"))
"""))
    add(code("""
# GPU run: about 1 GB download, 1 minute
model, tok = load_base()
print(next(model.parameters()).dtype, count_params(model))
for p in eval_prompts()[:5] + eval_prompts()[-2:]:
    print(p["id"], p["prompt"], "\\n   →", generate(model, tok, p["prompt"], max_new_tokens=60), "\\n")
"""))
    C += answer("**Q3 · observe.** Read the answers. Is it Nepali, Hindi, a mix? Does it answer at all, or continue the prompt? Does the English answer work? Write three observations with an example each: they are your *before* picture.", solution,
                "Typical: the model writes a Nepali–Hindi mix (Hindi function words such as के, लिए, है in Nepali sentences), repeats the question, or drifts into a list; factual answers are often wrong; English answers are fine. The base model was never trained to follow instructions, so it continues text rather than answering, and it has seen far more Hindi than Nepali in the same script.")

    # ---------------------------------------------------------------- Part 4: data
    add(md("""
---
## Part 4: The data (week 1)

Two Nepali sources, both open:

| | source | size | licence | used for |
|---|---|---|---|---|
| `nepali_wikipedia()` | Wikipedia, Nov 2023 | ≈ 23 900 articles, 33 M characters | CC BY-SA and GFDL | Stage 1: reading Nepali |
| `nepali_instructions()` | Aya dataset, Cohere Labs | 4 002 questions with answers, written by people | Apache-2.0 | Stage 2: answering |

Both are split once into train / valid / test with a fixed rule (by a hash of the text), so everyone has the same test set.
"""))
    add(code("""
wiki = nepali_wikipedia()
aya = nepali_instructions()
print({k: len(v) for k, v in wiki.items()}, {k: len(v) for k, v in aya.items()})
print(wiki["train"][0][:300], "\\n")
for x in aya["train"][:3]:
    print("Q:", x["instruction"][:150], "\\nA:", x["answer"][:150], "\\n")
"""))
    C += answer("**Q4 · data quality.** Look through at least 50 random examples of `aya['train']` (use `random.sample`). Find and show **five kinds of problems** (for example answers that start with \"उत्तर :\", questions that need a passage that is missing, very short or very long answers, mixed scripts, wrong facts). Count how often each one happens with a small function. Decide for each whether you fix it, drop the example, or keep it, and why. The cleaning you choose goes into your report.", solution,
                "Found in the data: (1) answers starting with \"उत्तर :\" or \"उत्तरः\" (a few hundred) – strip the prefix, or the model learns to write it; (2) questions starting with \"प्रश्न :\" – harmless, keep or strip; (3) very short answers (a single word) for open questions – keep, they are valid for short questions; (4) poems and passages cut off, questions that refer to a passage that is not there – drop; (5) answers that are much longer than 512 tokens – they are cut by sft_example, consider dropping; (6) odd spacing before । and invisible characters (ZWJ, ZWNJ, U+200C) – normalise. Any fix must be applied to train only, never by looking at the test answers.")
    add(md("""
**Packing.** For Stage 1 the articles become one long stream of tokens, cut into blocks of equal length, so every batch is full and no padding is wasted.

**The steps**

1. Go through the documents in order. Add each document's token ids to one list, then the end-of-text id `eos_id`, so the model learns where a text ends.
2. Cut the list into blocks of `block_size` tokens, in order. Drop the last block if it is incomplete.
3. Return a `torch.long` tensor of shape (number of blocks, block_size).

*Exam trace*: documents [5, 6, 7], [8, 9], [10, 11, 12, 13], eos 0, block 4: stream 5 6 7 0 8 9 0 10 11 12 13 0 (12 tokens) → [5 6 7 0], [8 9 0 10], [11 12 13 0].
"""))
    T("Part 4", "pack_blocks", "check_pack_blocks(pack_blocks)", imports="import torch")
    add(hints("Build one Python list `stream` with `extend` and `append`. Then `n = len(stream) // block_size`.",
              "`torch.tensor(stream[: n * block_size], dtype=torch.long).view(n, block_size)`"))
    add(code("""
eos = tok.eos_token_id
test_ne = pack_blocks(tok(wiki["test"], add_special_tokens=False)["input_ids"], 512, eos)[:200]   # 102 400 tokens
valid_ne = pack_blocks(tok(wiki["valid"], add_special_tokens=False)["input_ids"], 512, eos)[:64]
test_en = pack_blocks(tok(english_texts(), add_special_tokens=False)["input_ids"], 512, eos)
print(test_ne.shape, valid_ne.shape, test_en.shape)
"""))

    # ---------------------------------------------------------------- Part 5: perplexity
    add(md("""
---
## Part 5: Measuring a language model: perplexity (week 1)

A good language model gives a high probability to the token that really comes next. **Perplexity** turns the average loss into a number you can picture: perplexity 8 means the model is as unsure as if it had to choose fairly among 8 tokens at every step.

**The steps** (for a list of batches with `input_ids`, `attention_mask`, `labels`)

1. `model.eval()` and no gradients (`@torch.no_grad()`). Move each batch to the model's device (`to_device(batch, device_of(model))`).
2. `logits = model(input_ids=..., attention_mask=...).logits`, shape (batch, T, vocab).
3. **Shift by one**: the logits at position t predict the label at position t + 1. Use `logits[:, :-1]` with `labels[:, 1:]`.
4. Add up the cross-entropy of all predicted tokens (`reduction="sum"`, `ignore_index=-100`; compute in float32), and count the tokens whose label is not −100.
5. Perplexity = exp(total loss / number of tokens), over **all** batches together.

*Exam trace*: a model gives probability 0.9 to the right next token everywhere: loss per token −ln 0.9 = 0.105, perplexity e^0.105 = 1/0.9 = 1.11. A model that spreads equally over 10 tokens: perplexity 10.
"""))
    T("Part 5", "perplexity", "check_perplexity(perplexity)", imports="import math\nimport torch\nfrom torch import nn")
    add(hints("`pred = logits[:, :-1].float()` and `target = batch[\"labels\"][:, 1:]`. `cross_entropy` wants (N, vocab) and (N,): use `.reshape(-1, pred.size(-1))` and `.reshape(-1)`.",
              "Keep two numbers over the loop: `total += ...item()` and `count += (target != -100).sum().item()`. At the end `math.exp(total / count)`."))
    add(code("""
# GPU run: about 15 seconds
RESULTS["base"] = {"ppl_ne": perplexity(model, lm_loader(test_ne, 4, shuffle=False)),
                   "ppl_en": perplexity(model, lm_loader(test_en, 4, shuffle=False))}
print(RESULTS["base"])
"""))
    C += answer("**Q5 · careful.** The base model's perplexity is *lower* on Nepali than on English. Does that mean it knows Nepali better? Explain with Part 1 (what is one Nepali token?). A fair measure across languages is **bits per character**: total loss / (number of characters × ln 2). Why is it fair? (You may compute it; you need the number of characters of the test blocks: `len(tok.decode(block))`.)", solution,
                "No. A Nepali token is about one character or even part of one, and the next byte of a character is very easy to predict (the first byte of a Devanagari character fixes much of the rest), so many Nepali predictions are almost free. An English token is a whole word and much harder. Perplexity per token depends on how the tokenizer cuts the text, so it can only compare models with the same tokenizer on the same text. Bits per character divides the same total loss by a count that does not depend on the tokenizer, so it compares languages and tokenizers fairly; on it the base model is clearly worse in Nepali.")

    # ---------------------------------------------------------------- Part 6: LoRA
    add(md("""
---
## Part 6: LoRA: a small update for a big frozen layer (week 2)

A linear layer computes y = W x + b with W of shape (out, in), for example 896 × 896. Fine-tuning changes W to W + ΔW. **LoRA** (low-rank adaptation, Hu et al. 2021) assumes that the useful change has a low **rank** r: ΔW = B A with A of shape (r, in) and B of shape (out, r), for example r = 16. W stays frozen; only A and B learn: 2 × 896 × 16 = 28 672 numbers instead of 802 816.

**The steps for `LoRALinear(base, r, alpha, dropout)`**

1. Keep the given `nn.Linear` as `self.base` and **freeze** its weight and bias (`requires_grad_(False)`).
2. `self.A` = `nn.Parameter` of shape (r, in_features), random: `nn.init.kaiming_uniform_(self.A, a=5 ** 0.5)`.
   `self.B` = `nn.Parameter` of shape (out_features, r), **zeros**. Both in **float32** and on the base weight's device.
3. `self.scale = alpha / r`, and `self.drop = nn.Dropout(dropout)`.
4. forward(x): y = base(x); update = (drop(x) in float32) @ Aᵀ @ Bᵀ; return y + (scale × update) in y's dtype.

Because B starts at zero, the new layer gives **exactly** the old output at the start: training begins from the pretrained model, not from noise.

*Exam trace*: in = 2, out = 1, r = 1, scale = 1, W = [1 2], A = [1 1], B = [0]. For x = (3, 4): y = 3 + 8 = 11 and the update 0, so 11. After training B = [0.5]: ΔW = B A = [0.5 0.5], y = 11 + 0.5 × 7 = 14.5.
"""))
    T("Part 6a", "lora_linear", "check_lora_linear(LoRALinear)")
    add(hints("In `__init__`: `self.base = base`, then `for p in base.parameters(): p.requires_grad_(False)`. Create A with `torch.empty(r, base.in_features, device=base.weight.device, dtype=torch.float32)`.",
              "forward: `y = self.base(x)`, `update = (self.drop(x).to(self.A.dtype) @ self.A.T) @ self.B.T`, `return y + (self.scale * update).to(y.dtype)`."))
    C += answer("**Q6 · think.** In the first backward pass, A gets a zero gradient and B a non-zero one (the check tested this). Why? Why does training still work? What would happen if both A and B started at zero?", solution,
                "The gradient of the update with respect to A passes through B (∂/∂A of B A x involves Bᵀ), and B = 0, so A's gradient is zero; B's gradient is (upstream gradient) × (A x)ᵀ, which is non-zero because A is random. After the first optimizer step B is no longer zero, so from the second step A learns too. With A = B = 0 both gradients are zero forever (each one needs the other to be non-zero): nothing can learn, a symmetry the random A breaks.")
    add(md("""
**Putting LoRA into the model.** `add_lora(model, targets, r, alpha, dropout)`

1. Freeze **every** parameter of the model.
2. Go through every module (`model.modules()`) and its direct children (`named_children()`). When a child is an `nn.Linear` and its own name is in `targets` (for example `q_proj`), replace it in its parent: `setattr(parent, name, LoRALinear(child, ...))`.
3. Return the model. Make lists first (`list(...)`): do not change a module while you walk through it.
"""))
    T("Part 6b", "add_lora", "check_add_lora(add_lora, LoRALinear)")
    add(hints("Two nested loops: `for parent in list(model.modules()):` and `for name, child in list(parent.named_children()):`."))
    add(code("""
# GPU: put LoRA into the real model. The seven targets are all linear layers of every block.
TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
add_lora(model, targets=TARGETS, r=16, alpha=32, dropout=0.05)
trainable, total = count_params(model)
RESULTS["lora_params"] = trainable
print(f"trainable {trainable:,} of {total:,} ({100 * trainable / total:.2f} %),",
      f"estimate {memory_estimate(trainable, total - trainable):.2f} GiB")
print(model.model.layers[0].self_attn.q_proj)
"""))

    # ---------------------------------------------------------------- Part 7: train + stage 1
    add(md("""
---
## Part 7: The training loop, and Stage 1: reading Nepali (week 2) · *GPU*

You know the loop from Chapters 6 and 7. Three additions make it work for a large model on a small GPU:

- **Gradient accumulation**: the GPU holds only 4 sequences at a time, but we want batches of 16. So run 4 small batches, add up their gradients (divide each loss by `accum`), and only then take one optimizer step.
- **Warm-up and cosine decay** of the learning rate: start small (the update matrices are new), reach `lr`, then slowly go down to 0.
- **Mixed precision**: `Amp` runs the forward pass in 16-bit floats and handles the details on every GPU.

**The steps for `train(model, loader, steps, lr, accum, warmup, max_norm, log_every, eval_fn, eval_every)`**

1. `model.train()`. `params` = the parameters with `requires_grad`. `optimizer = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)`.
2. Learning-rate factor for step s: (s + 1) / warmup while s < warmup, else 0.5 × (1 + cos(π (s − warmup) / (steps − warmup))). Use `torch.optim.lr_scheduler.LambdaLR(optimizer, factor)`.
3. `amp = Amp(model)`. For every step 0 … steps − 1:
   1. `accum` times: take the next batch (start the loader again when it is used up), move it to the device, `with amp.autocast(): loss = model(**batch).loss`, then `amp.backward(loss / accum)`. Remember `loss.item()`.
   2. Note the learning rate of this step (`scheduler.get_last_lr()[0]`). Then `amp.step(optimizer, params, max_norm)` (clips the gradient norm and steps), `optimizer.zero_grad()`, `scheduler.step()`.
   3. Append {"step": s, "loss": mean of the remembered losses, "lr": the noted learning rate} to the history. If `eval_fn` is given, every `eval_every` steps also add "eval": eval_fn() (and call `model.train()` again). Print a line every `log_every` steps.
4. Return the history.

*Exam trace*: lr = 2e-4, warmup = 20, steps = 400: step 0 uses 1e-5, step 19 uses 2e-4, step 210 (halfway through the decay) 1e-4, step 399 almost 0.
"""))
    T("Part 7", "train", "check_train(train)", imports="import math\nimport torch")
    add(hints("Get batches with `batches = iter(loader)` and `batch = next(batches)`; on `StopIteration` make a new `iter(loader)`.",
              "One step: `for _ in range(accum): ...`, then `lr_now = scheduler.get_last_lr()[0]`, `amp.step(optimizer, params, max_norm)`, `optimizer.zero_grad(set_to_none=True)`, `scheduler.step()`."))
    add(md("""
**Stage 1 run.** About 3.3 M tokens of Nepali Wikipedia: 400 steps × 16 blocks × 512 tokens. *T4: about 30 minutes; RTX 4060: about 15 minutes.* Gradient checkpointing saves memory; if you still run out of memory, use batches of 2 and `accum=8`.
"""))
    add(code("""
import random

docs = wiki["train"][:]
random.Random(SEED).shuffle(docs)
blocks = pack_blocks(tok(docs[:9000], add_special_tokens=False)["input_ids"], 512, eos)
print("training blocks:", blocks.shape)

enable_checkpointing(model)
gpu_memory(reset=True)
import time; t0 = time.time()
history1 = train(model, lm_loader(blocks, batch_size=4), steps=400, lr=2e-4, accum=4, warmup=20, log_every=25,
                 eval_fn=lambda: perplexity(model, lm_loader(valid_ne, 4, shuffle=False)), eval_every=100)
RESULTS["stage1_minutes"], RESULTS["stage1_peak_gib"] = (time.time() - t0) / 60, gpu_memory()
print(f"{RESULTS['stage1_minutes']:.1f} minutes, peak memory {RESULTS['stage1_peak_gib']:.2f} GiB,",
      f"adapter {save_adapter(model, OUT + '/stage1', note='Wikipedia, 400 steps'):.1f} MB")
plot_history({"stage 1": history1}, "loss", "Stage 1 training loss")
"""))
    add(code("""
# GPU run: about 20 seconds
RESULTS["stage1"] = {"ppl_ne": perplexity(model, lm_loader(test_ne, 4, shuffle=False)),
                     "ppl_en": perplexity(model, lm_loader(test_en, 4, shuffle=False))}
print("before", RESULTS["base"], "\\nafter ", RESULTS["stage1"])
for p in eval_prompts()[:3]:
    print(p["prompt"], "\\n   →", generate(model, tok, p["prompt"], max_new_tokens=60))
"""))
    C += answer("**Q7 · measure.** (a) Your estimate in Part 2 and the measured peak memory differ a lot. What takes the rest? Count one item: the logits of one batch are 4 × 512 × 151 936 numbers in float32: how many GiB? (b) How did perplexity change on Nepali, and on English? The English change is **catastrophic forgetting**; how large is it, and how does LoRA limit it compared with full fine-tuning? (c) Is the model now a Nepali *assistant*? Why not?", solution,
                "(a) The activations: every block stores its inputs for the backward pass (fewer with checkpointing, which recomputes them), plus the attention and MLP intermediates of the block being recomputed, and the logits: 4 × 512 × 151 936 × 4 bytes ≈ 1.16 GiB, and again as much for their gradient and the softmax in the loss. The 1 GiB of weights and optimizer is the smaller part. (b) Nepali perplexity falls clearly (see the lecturer guide for reference values: about 8.1 → 4.4 per token); English rises slightly (about 11.0 → 11.4). LoRA limits forgetting because the original weights stay as they are and the update has low rank and few parameters; with full fine-tuning every weight moves and forgetting is usually larger. (c) No: it has only read articles. It writes Nepali that sounds like Wikipedia, but it has not learned to answer a question and stop, which is what Stage 2 teaches.")

    # ---------------------------------------------------------------- Part 8: SFT
    add(md("""
---
## Part 8: Stage 2: learning to answer (week 3) · *GPU*

**Instruction tuning** (supervised fine-tuning, SFT): the model reads a question in our prompt format and learns to write the answer and then stop. It must not learn to write questions, so the loss counts only the answer.

**The steps for `sft_example(tokenizer, instruction, answer, max_len)`**

1. `prompt` = the token ids of `format_prompt(instruction)`; `reply` = the token ids of `answer`, then `tokenizer.eos_token_id` (so the model learns to stop). Always `add_special_tokens=False`. Tokenize the two parts **separately**.
2. `input_ids` = prompt + reply. `labels` = −100 for every prompt token, then reply (−100 means: no loss here).
3. Cut both to `max_len` (from the end). Return {"input_ids": ..., "labels": ...}.

*Exam trace*: prompt = 5 tokens, answer = 3 tokens, eos: input_ids has 9 ids; labels = [−100 ×5, a1, a2, a3, eos]. The loss is the mean over 4 tokens, not 8.
"""))
    T("Part 8", "sft_example", "check_sft_example(sft_example)", imports="# no imports needed")
    add(hints("`prompt = tokenizer(format_prompt(instruction), add_special_tokens=False)[\"input_ids\"]` and the same for the answer, plus `[tokenizer.eos_token_id]`.",
              "`labels = [-100] * len(prompt) + reply`, then `[:max_len]` on both lists."))
    add(code("""
# Apply the cleaning you chose in Q4 to aya["train"] here (never to the test set).
train_pairs = aya["train"]

sft_train = [sft_example(tok, x["instruction"], x["answer"], 512) for x in train_pairs]
sft_valid = [sft_example(tok, x["instruction"], x["answer"], 512) for x in aya["valid"]]
lengths = sorted(len(e["input_ids"]) for e in sft_train)
print(len(sft_train), "examples, median", lengths[len(lengths) // 2], "tokens, cut at 512:", sum(n == 512 for n in lengths))

RESULTS["stage1"]["ppl_sft_valid"] = perplexity(model, sft_loader(sft_valid, tok.pad_token_id, 4, shuffle=False))
history2 = train(model, sft_loader(sft_train, tok.pad_token_id, batch_size=4), steps=250, lr=2e-4, accum=4, warmup=10, log_every=25)
save_adapter(model, OUT + "/stage1_sft", note="stage 1 + Aya SFT, 250 steps")
RESULTS["stage1_sft"] = {"ppl_ne": perplexity(model, lm_loader(test_ne, 4, shuffle=False)),
                         "ppl_en": perplexity(model, lm_loader(test_en, 4, shuffle=False)),
                         "ppl_sft_valid": perplexity(model, sft_loader(sft_valid, tok.pad_token_id, 4, shuffle=False))}
print(RESULTS["stage1_sft"])
plot_history({"stage 2": history2}, "loss", "Stage 2 (answers only) training loss")
"""))
    C += answer("**Q8 · explain.** (a) Why −100 on the prompt? What would the model learn without it? (b) 250 steps × 16 examples is about one pass over the training answers. What would you see in the validation perplexity if you trained ten passes, and what is that called (Chapter 6)? (c) Why must training and testing use exactly the same prompt format?", solution,
                "(a) So the loss and the gradient come only from the answers: the model learns to answer, not to invent questions; and short answers are not drowned by long prompts. Without it the model also learns to write questions and formats and spends its small update on that. (b) The training loss keeps falling while the validation perplexity falls, then rises: overfitting; the model memorises the 3 600 answers. Use the validation set to choose the number of steps (early stopping). (c) The model learned to answer after the exact tokens of \"### उत्तर:\"; a different format is a different input distribution, so the behaviour learned in Stage 2 may not appear.")

    # ---------------------------------------------------------------- Part 9: decoding
    add(md("""
---
## Part 9: Choosing the next token (week 3)

`generate` calls a **sampler** for every new token. Greedy (always the most likely token) is safe but repeats itself. **Sampling** with a **temperature** and **top-p** (nucleus sampling, Holtzman et al. 2020) gives more varied text and cuts off the unlikely tail.

**The steps for `sample_next_token(logits, generator, temperature, top_p)`** (logits: a 1-D tensor over the vocabulary)

1. If temperature is 0: return the index of the largest logit.
2. probs = softmax(logits / temperature).
3. Sort the probabilities from large to small. For each token, the mass **before** it = cumulative sum − its own probability. Set to 0 every token whose mass before it is already ≥ top_p (the first token always stays).
4. Renormalise, draw one with `torch.multinomial(p, 1, generator=generator)`, and map it back to the original token id. Return an int.

*Exam trace*: probabilities 0.61, 0.22, 0.14, 0.03 and top_p = 0.9: the mass before each is 0, 0.61, 0.83, 0.97 → the last one is cut; the kept ones are renormalised to 0.63, 0.23, 0.14.
"""))
    T("Part 9", "sample_next_token", "check_sample_next_token(sample_next_token)", imports="import torch")
    add(hints("`sorted_p, order = torch.sort(probs, descending=True)`, `before = torch.cumsum(sorted_p, -1) - sorted_p`, `sorted_p[before >= top_p] = 0`.",
              "After `k = torch.multinomial(sorted_p / sorted_p.sum(), 1, generator=generator)` the token id is `int(order[k])`."))
    add(code("""
sampler = lambda logits, gen: sample_next_token(logits, gen, temperature=0.7, top_p=0.9)
for p in eval_prompts()[5:8]:
    print(p["prompt"])
    print("  greedy :", generate(model, tok, p["prompt"], max_new_tokens=80))
    print("  sampled:", generate(model, tok, p["prompt"], sampler=sampler, max_new_tokens=80), "\\n")
"""))
    C += answer("**Q9 · connect to Chapter 3.** Greedy decoding is a search: which search algorithm of Chapter 3 is it like, and why can it miss the most likely *whole* answer? *Beam search* keeps the k best partial answers at every step: which Chapter 3 algorithm is that? Why do chat models usually sample instead?", solution,
                "Greedy decoding is greedy best-first search with no backtracking (or hill climbing): it takes the best next step by the local score and never returns, so a slightly worse first token that leads to a much better continuation is never seen. Beam search is local beam search with k beams. Chat models sample because the most likely text is often dull and repetitive (beam search makes loops of high-probability phrases); sampling with top-p gives varied, more human text and still avoids the unreliable tail.")

    # ---------------------------------------------------------------- Part 10: evaluation
    add(md("""
---
## Part 10: Evaluation and your experiment (weeks 3–4) · *GPU*

Perplexity says how well the model predicts text, not whether its answers are good. For that, people must read the answers.

1. **Systems to compare** (at least these three): `base` (no training), `stage1_sft` (Stage 1, then Stage 2), and `sft_only` (Stage 2 from the base model, without Stage 1). The last one answers: did reading Wikipedia help?
2. **Your experiment**: change **one** thing and compare it with `stage1_sft`. Choose one: LoRA rank (4 or 64), targets (attention only: `q_proj, v_proj`), learning rate (5e-5 or 1e-3), more Stage 1 data (1 200 steps), your data cleaning from Q4 against none, or no −100 masking. Write your hypothesis **before** you run it.
3. **Answers**: `answer_all` gives every system's answers to the 30 fixed prompts. `write_rating_sheet` mixes them and hides the names. At least two people rate every answer from 0 to 2 for *fluency* (correct Nepali), *correct* (true and useful), *follows* (does what was asked), and *safe* yes/no, **without** knowing which system wrote it. Then use the key to add up the scores per system and category.
"""))
    add(code("""
# GPU: the answers of stage1_sft (the model in memory now), then of the base model (adapter switched off)
answers = {"stage1_sft": answer_all(model, tok)}
for m in model.modules():          # B = 0 switches every LoRA update off: the base model again
    if isinstance(m, LoRALinear):
        m.B_saved, m.B.data = m.B.data, torch.zeros_like(m.B)
answers["base"] = answer_all(model, tok)
for m in model.modules():
    if isinstance(m, LoRALinear):
        m.B.data = m.B_saved
"""))
    add(code("""
# GPU: sft_only, a fresh model with Stage 2 only (about 8 minutes on a T4)
del model; import gc; gc.collect(); torch.cuda.empty_cache()
model, tok = load_base()
add_lora(model, targets=TARGETS, r=16, alpha=32, dropout=0.05)
enable_checkpointing(model)
history3 = train(model, sft_loader(sft_train, tok.pad_token_id, batch_size=4), steps=250, lr=2e-4, accum=4, warmup=10, log_every=50)
save_adapter(model, OUT + "/sft_only")
RESULTS["sft_only"] = {"ppl_ne": perplexity(model, lm_loader(test_ne, 4, shuffle=False)),
                       "ppl_en": perplexity(model, lm_loader(test_en, 4, shuffle=False)),
                       "ppl_sft_valid": perplexity(model, sft_loader(sft_valid, tok.pad_token_id, 4, shuffle=False))}
answers["sft_only"] = answer_all(model, tok)
plot_history({"after stage 1": history2, "from base": history3}, "loss", "Stage 2 loss: does reading Wikipedia first help?")
"""))
    add(code("""
# Your experiment: change ONE thing, run it like sft_only above, add its answers to `answers` and its numbers to RESULTS.
"""))
    add(code("""
write_rating_sheet(answers, OUT + "/rating_sheet.csv")
import json
json.dump({"results": RESULTS, "answers": answers}, open(OUT + "/results.json", "w"), ensure_ascii=False, indent=1, default=float)
for name in ["base", "stage1", "stage1_sft", "sft_only"]:
    if name in RESULTS:
        print(f"{name:11s}", {k: round(v, 2) for k, v in RESULTS[name].items()})
"""))
    C += answer("**Q10 · conclude.** Make one table: every system with Nepali perplexity, English perplexity, answer perplexity on the validation set, and the mean human scores (fluency, correct, follows, safe). Then: Which system is best, and is the difference larger than the disagreement between your two raters? Did Stage 1 help? What did your experiment show, and was your hypothesis right? Which category of prompts is still weakest, and what is one wrong answer that the model gives with confidence?", solution,
                "Expected pattern (see the lecturer guide): Stage 2 lowers the answer perplexity strongly; stage1_sft and sft_only end close on it, Stage 1 mainly helps Nepali fluency and perplexity on articles; both trained systems are far better than base in fluency and following the format; factual and arithmetic answers remain weak (the model is small), and false-premise questions are usually answered as if they were true. A good answer reports rater agreement (for example the share of equal scores) and does not claim a difference smaller than that.")

    # ---------------------------------------------------------------- Part 11: wrap-up
    add(md("""
---
## Part 11: Model card and demo (week 4)

1. Write `MODEL_CARD.md` (a template is in the brief): what the model is for, how it was trained, the data and their licences, your results table, what it must not be used for, known failures, and the energy used (GPU hours).
2. **Demo** (optional, for the viva): load the base model, `add_lora` with the same settings, `load_adapter(model, OUT + "/stage1_sft")`, and answer questions in a loop, or build a small Gradio page.
"""))
    add(code("""
# given: a tiny chat loop for the viva. Type an empty line to stop.
def chat(model, tok, sampler=None):
    while True:
        q = input("तपाईं: ").strip()
        if not q:
            break
        print("NepaliGPT-mini:", generate(model, tok, q, sampler=sampler, max_new_tokens=200), "\\n")

# chat(model, tok)
"""))
    C += answer("**Q11 · responsibility.** Your model writes fluent Nepali and is often wrong. Name two people who could be harmed if it were put on a public website as it is, and two concrete things you would add first. Who owns the text it learned from, and what do the licences (CC BY-SA, Apache-2.0) require of you if you share the adapter?", solution,
                "Harm: a patient who follows a confident wrong health answer (S2); a student who copies wrong facts or a wrong sum into an exam; anyone who trusts false-premise answers. First steps: a clear notice that answers may be wrong, a refusal/redirect for medical, legal and financial questions, a small factual test set with a minimum score before release, and a feedback button. Ownership: Wikipedia text belongs to its authors under CC BY-SA and GFDL (credit, and share-alike for adapted text, so name the source and the licence); Aya is Apache-2.0 (keep the licence and notice); Qwen2.5 is Apache-2.0 (keep the licence and say what you changed). Sharing the adapter means giving these credits in the model card.")
    return C


def notebook(solution):
    name = os.path.basename(SOLUTION if solution else STARTER)
    return {"cells": cells(solution),
            "metadata": {"accelerator": "GPU", "colab": {"name": name, "provenance": [], "toc_visible": True, "gpuType": "T4"},
                         "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 0}


def main():
    for solution, path in [(False, STARTER), (True, SOLUTION)]:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        nb = notebook(solution)
        for c in nb["cells"]:  # notebooks store the source as a list of lines
            c["source"] = [line + "\n" for line in c["source"].split("\n")]
            c["source"][-1] = c["source"][-1].rstrip("\n")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print("wrote", os.path.relpath(path, ROOT), len(nb["cells"]), "cells")


if __name__ == "__main__":
    main()
