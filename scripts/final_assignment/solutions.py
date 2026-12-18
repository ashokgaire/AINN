"""Reference solutions for the NepaliGPT-mini assignment. build.py puts each one into the solution notebook.

Each function is kept as plain source text, so the notebook cell shows exactly this code.
"""

TOKENS_PER_WORD = '''
def tokens_per_word(tokenizer, texts):
    """The average number of tokens per word over all texts (words are split on white space)."""
    tokens = sum(len(tokenizer(t, add_special_tokens=False)["input_ids"]) for t in texts)
    words = sum(len(t.split()) for t in texts)
    return tokens / words
'''

MEMORY_ESTIMATE = '''
def memory_estimate(n_trainable, n_frozen, weight_bytes=2):
    """GiB for the weights and the optimizer: frozen parameters cost weight_bytes each,
    trainable ones 16 bytes each (weight, gradient, Adam m and v, 4 bytes each). Activations are not counted."""
    return (n_frozen * weight_bytes + n_trainable * 16) / 2 ** 30
'''

PACK_BLOCKS = '''
def pack_blocks(docs, block_size, eos_id):
    """Join all token lists into one stream with eos_id after every document, cut it into
    blocks of block_size tokens, drop the incomplete last block. Return a LongTensor (n_blocks, block_size)."""
    stream = []
    for ids in docs:
        stream.extend(ids)
        stream.append(eos_id)
    n = len(stream) // block_size
    return torch.tensor(stream[: n * block_size], dtype=torch.long).view(n, block_size)
'''

LORA_LINEAR = '''
class LoRALinear(nn.Module):
    """A frozen nn.Linear plus a trainable low-rank update: y = base(x) + scale * (x A^T) B^T, scale = alpha / r."""

    def __init__(self, base, r=8, alpha=16, dropout=0.05):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad_(False)
        dev = base.weight.device
        self.A = nn.Parameter(torch.empty(r, base.in_features, device=dev, dtype=torch.float32))
        self.B = nn.Parameter(torch.zeros(base.out_features, r, device=dev, dtype=torch.float32))
        nn.init.kaiming_uniform_(self.A, a=5 ** 0.5)
        self.scale = alpha / r
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        y = self.base(x)
        update = (self.drop(x).to(self.A.dtype) @ self.A.T) @ self.B.T
        return y + (self.scale * update).to(y.dtype)
'''

ADD_LORA = '''
def add_lora(model, targets=("q_proj", "k_proj", "v_proj", "o_proj"), r=8, alpha=16, dropout=0.05):
    """Freeze every parameter, then replace each nn.Linear whose own name is in targets by a LoRALinear around it."""
    for p in model.parameters():
        p.requires_grad_(False)
    for parent in list(model.modules()):
        for name, child in list(parent.named_children()):
            if name in targets and isinstance(child, nn.Linear):
                setattr(parent, name, LoRALinear(child, r=r, alpha=alpha, dropout=dropout))
    return model
'''

SFT_EXAMPLE = '''
def sft_example(tokenizer, instruction, answer, max_len=512):
    """input_ids: prompt tokens + answer tokens + eos. labels: -100 for the prompt, then the answer tokens + eos.
    Both cut to max_len."""
    prompt = tokenizer(format_prompt(instruction), add_special_tokens=False)["input_ids"]
    reply = tokenizer(answer, add_special_tokens=False)["input_ids"] + [tokenizer.eos_token_id]
    input_ids = (prompt + reply)[:max_len]
    labels = ([-100] * len(prompt) + reply)[:max_len]
    return {"input_ids": input_ids, "labels": labels}
'''

PERPLEXITY = '''
@torch.no_grad()
def perplexity(model, batches):
    """exp(mean negative log-likelihood per predicted token). Position t predicts token t + 1; labels of -100 do not count."""
    model.eval()
    dev = device_of(model)
    total, count = 0.0, 0
    for batch in batches:
        batch = to_device(batch, dev)
        logits = model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"]).logits
        pred = logits[:, :-1].float()
        target = batch["labels"][:, 1:]
        total += nn.functional.cross_entropy(pred.reshape(-1, pred.size(-1)), target.reshape(-1),
                                             ignore_index=-100, reduction="sum").item()
        count += (target != -100).sum().item()
    return math.exp(total / count)
'''

SAMPLE_NEXT_TOKEN = '''
def sample_next_token(logits, generator, temperature=0.7, top_p=0.9):
    """Temperature 0: the largest logit. Otherwise softmax(logits / temperature), keep the smallest set of the most
    likely tokens whose probability adds up to at least top_p, renormalise, and draw one with the generator."""
    if temperature == 0:
        return int(torch.argmax(logits))
    probs = torch.softmax(logits.float() / temperature, dim=-1)
    sorted_p, order = torch.sort(probs, descending=True)
    before = torch.cumsum(sorted_p, dim=-1) - sorted_p     # the mass of the tokens ranked above each token
    sorted_p[before >= top_p] = 0.0                        # the first token always stays (before = 0)
    sorted_p = sorted_p / sorted_p.sum()
    k = torch.multinomial(sorted_p, 1, generator=generator)
    return int(order[k])
'''

TRAIN = '''
def train(model, loader, steps, lr=2e-4, accum=4, warmup=20, max_norm=1.0, log_every=0, eval_fn=None, eval_every=0):
    """AdamW on the trainable parameters, `accum` batches per optimizer step, linear warm-up for `warmup` steps,
    then cosine decay to 0 at `steps`. Return one dict per step: step, loss (mean of its batches), lr (and eval)."""
    model.train()
    dev = device_of(model)
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)

    def factor(s):
        if s < warmup:
            return (s + 1) / warmup
        return 0.5 * (1 + math.cos(math.pi * (s - warmup) / max(1, steps - warmup)))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, factor)
    amp = Amp(model)
    history, batches = [], iter(loader)
    for step in range(steps):
        losses = []
        for _ in range(accum):
            try:
                batch = next(batches)
            except StopIteration:              # the loader is used up: start it again
                batches = iter(loader)
                batch = next(batches)
            with amp.autocast():
                loss = model(**to_device(batch, dev)).loss
            amp.backward(loss / accum)
            losses.append(loss.item())
        lr_now = scheduler.get_last_lr()[0]
        amp.step(optimizer, params, max_norm)
        optimizer.zero_grad(set_to_none=True)
        scheduler.step()
        entry = {"step": step, "loss": sum(losses) / len(losses), "lr": lr_now}
        if eval_fn and eval_every and (step + 1) % eval_every == 0:
            entry["eval"] = eval_fn()
            model.train()
        history.append(entry)
        if log_every and (step + 1) % log_every == 0:
            print(f"step {step + 1:5d}  loss {entry['loss']:.4f}  lr {lr_now:.2e}" +
                  (f"  eval {entry['eval']:.3f}" if "eval" in entry else ""))
    return history
'''

ALL = {
    "tokens_per_word": TOKENS_PER_WORD, "memory_estimate": MEMORY_ESTIMATE, "pack_blocks": PACK_BLOCKS,
    "LoRALinear": LORA_LINEAR, "add_lora": ADD_LORA, "sft_example": SFT_EXAMPLE, "perplexity": PERPLEXITY,
    "sample_next_token": SAMPLE_NEXT_TOKEN, "train": TRAIN,
}
