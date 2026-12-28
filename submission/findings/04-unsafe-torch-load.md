# 04 - Unsafe checkpoint loading: torch.load with weights_only=False

**Where:**
- `training/m5_preference/dpo_trainer.py:269`
- `training/m5_preference/grpo_trainer.py:209`
- `training/m5_preference/reward_trainer.py:218`
- `training/m5_preference/ppo_trainer.py:305`
- `training/m1_transformer/generate.py:33`

Note: `training/m3_sft/lora.py:179` already uses `weights_only=True`, so the safe form is known in this codebase.

**What:** `torch.load(..., weights_only=False)` loads a checkpoint with the full Python pickle machinery. A crafted checkpoint can run code when it is loaded.

**Why it matters:** checkpoints are files that people download, share, or copy from other machines. Anyone who can put a file in the path used by the loader (or convince a user to load it) gets code execution with the user's permissions. No server endpoint is needed.

**How to reproduce:**

```
uv run python submission/evidence/04-torch-load/torch_load_proof.py
```

The script saves a checkpoint whose payload only creates a marker file, then loads it both ways.

Raw output (`submission/evidence/04-torch-load/output.txt`):

```
checkpoint written: .../submission/evidence/04-torch-load/malicious.pt
weights_only=True: refused -> UnpicklingError
marker exists before unsafe load: False
weights_only=False: returned
marker exists after unsafe load: True
```

`weights_only=True` refused the file. `weights_only=False` ran the payload (the marker file appeared).

**Fix:** use `weights_only=True` for plain state dicts (it works in all these call sites, since they load tensors and optimizers), or store checkpoints in safetensors. If a config object must be loaded, keep it separate and validate it.

**Severity:** Medium. It needs the victim to load an untrusted checkpoint, but the result is code execution.

**Not proven:** There is no HTTP endpoint that loads an attacker-supplied checkpoint, so this is not remote. The proof shows the unsafe load behavior, not a delivery path.

**Fix status:** fixed on branch `fixes` (`d3f8390`, `b48ed78`): `weights_only=True` at every call site, and checkpoint config is saved as a plain dict. Retest: `submission/evidence-fixes/04-torch-load/output-after.txt`; full suite 233 passed.

**Still open after the fix:**
- Checkpoints saved before this change contain a `GPTConfig` object and no longer load with `weights_only=True`.

**Further fix:** a one-time migration script that loads old files on a trusted machine and re-saves them with a plain dict config.
