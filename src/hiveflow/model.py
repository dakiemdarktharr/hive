import json
import threading
import time
import os
import shutil
import subprocess
from .common import require_colab
from .protocol import Reply


class TransformersModel:
    def __init__(self, config):
        require_colab()
        os.environ.setdefault("USE_TF", "0")
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        if not torch.cuda.is_available():
            raise RuntimeError("Select a Colab GPU runtime; CPU/local inference is disabled")
        self.torch = torch
        self.config = config
        revision = config["revision"]
        if len(revision) != 40:
            raise ValueError("Freeze an immutable 40-character HF model commit")
        self.tokenizer = AutoTokenizer.from_pretrained(config["id"], revision=revision,
                                                       trust_remote_code=False)
        options = {"revision": revision, "trust_remote_code": False, "device_map": "auto",
                   "dtype": torch.float16}
        if config.get("quantization") == "nf4":
            options["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True,
                bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
        self.model = AutoModelForCausalLM.from_pretrained(config["id"], **options)
        self.model.eval()
        self.lock = threading.Lock()

    def tokens(self, prompt):
        text = self.tokenizer.apply_chat_template([{"role": "user", "content": prompt}],
                tokenize=False, add_generation_prompt=True)
        return self.tokenizer(text, return_tensors="pt")

    def reservation(self, prompt):
        return self.tokens(prompt)["input_ids"].shape[1] + self.config["max_new_tokens"]

    def generate(self, prompt, seed):
        from transformers import set_seed
        with self.lock:
            set_seed(seed)
            inputs = self.tokens(prompt).to(self.model.device)
            count = inputs["input_ids"].shape[1]
            if count + self.config["max_new_tokens"] > self.config["context_limit"]:
                raise RuntimeError("context_limit_exceeded; no silent truncation")
            self.torch.cuda.synchronize()
            self.torch.cuda.reset_peak_memory_stats()
            start = time.perf_counter()
            cpu_start = time.process_time()
            with self.torch.inference_mode():
                output = self.model.generate(**inputs, do_sample=self.config.get("temperature", 0) > 0,
                    max_new_tokens=self.config["max_new_tokens"],
                    pad_token_id=self.tokenizer.eos_token_id,
                    **({"temperature": self.config["temperature"]} if self.config.get("temperature", 0) > 0 else {}))
            self.torch.cuda.synchronize()
            seconds = time.perf_counter() - start
            new = output[0, count:]
            return Reply(self.tokenizer.decode(new, skip_special_tokens=True), count, len(new), seconds,
                         self.torch.cuda.max_memory_allocated(), time.process_time() - cpu_start)

    def metadata(self):
        import transformers
        try:
            driver = subprocess.check_output(['nvidia-smi', '--query-gpu=name,driver_version,memory.total',
                                               '--format=csv,noheader'], text=True, timeout=5).strip()
        except (OSError, subprocess.SubprocessError):
            driver = None
        return {"model": self.config, "torch": self.torch.__version__,
                "transformers": transformers.__version__,
                "gpu": self.torch.cuda.get_device_name(), "cuda": self.torch.version.cuda,
                "driver_record": driver, "free_disk_bytes": shutil.disk_usage('/content').free,
                "determinism": "seeded, not guaranteed bitwise across hardware/sessions"}


class ScriptedModel:
    """Unit/integration fixture. Never report its outputs as LLM results."""
    def __init__(self, replies):
        self.replies = iter(replies)

    def reservation(self, prompt):
        return len(prompt) + 300

    def generate(self, prompt, seed):
        text = next(self.replies)
        text = json.dumps(text) if isinstance(text, dict) else text
        return Reply(text, len(prompt), len(text), 0)
