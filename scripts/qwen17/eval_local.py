# -*- coding: utf-8 -*-
"""LOCAL STAND-IN FOR THE TWO MODAL APPS, so the EXISTING eval harnesses run UNCHANGED on Kaggle against the v17 adapter (post-training eval, 2026-12-09). Imports no torch / CUDA: the model is injected.

Every harness under eval/ reaches the system through `modal.Cls.from_name(app, cls)()`:
  ("chike-inference", "ChikeModel")  -> `.run.remote(text)`, `.run_v2.remote(text, session=..., phrase=..., select=..., covers=..., cards=...)`, `.scored_facts.remote(q)`, `.card_scores.remote(q, items)`
  ("chike-core", "CoreQwen")         -> `.generate.remote(messages, schema, max_tokens)` / `.generate.spawn(...).get()`, `.generate_batch.remote(jobs)`, `.generate_many.remote(jobs)`
`install(...)` puts a fake `modal` module in sys.modules that returns these objects, and makes `chike.core_v2.client.ModalCore` return the same local core. Nothing else in a harness changes, so scorers, pins and refusal-to-rescore guards are the real ones.

The pieces that need weights or an index are INJECTED (generate, orchestrator, retrieve_scored, card_scores): the worker supplies the real ones; the tests supply fakes.
WHAT IS NOT IDENTICAL TO PRODUCTION, stated: production's core is vLLM with GUIDED JSON on AWQ weights; mode "hf_nf4" decodes UNGUIDED on NF4 weights (the strictest reading of the adapter: it must emit valid JSON by itself); the vllm_* modes use guided JSON like chike-core."""
import sys
import time
import types


class LocalCore:
    """The ModalCore interface (chike/core_v2/client.py) over an injected generate(messages, json_schema, max_tokens) -> {text, ...}."""

    def __init__(self, generate, build="local-eval", generate_batch=None):
        self._generate = generate
        self.generate_batch = generate_batch                                          # optional: list of {messages, json_schema, max_tokens} -> list of {text}; the worker batches real generation
        self.build = build
        self.last_latency_s = None
        self.last_build = build
        self.calls = 0
        self.json_failures = 0

    def _call(self, messages, schema, max_tokens):
        t0 = time.time()
        out = self._generate(messages, schema, max_tokens)
        self.calls += 1
        self.last_latency_s = round(time.time() - t0, 3)
        text = out["text"] if isinstance(out, dict) else out
        if schema:
            import json
            try:
                json.loads(text)
            except Exception:                                                       # noqa: BLE001
                self.json_failures += 1                                             # reported by the worker: an adapter that cannot emit valid JSON unguided is a finding
        return text

    def understand(self, messages, schema):
        return self._call(messages, schema, 400)

    def phrase(self, messages, max_tokens):
        return self._call(messages, None, max_tokens)

    def phrase_json(self, messages, schema, max_tokens):
        return self._call(messages, schema, max_tokens)


class _Remote:
    def __init__(self, fn):
        self._fn = fn

    def remote(self, *a, **k):
        return self._fn(*a, **k)

    def spawn(self, *a, **k):
        res = self._fn(*a, **k)
        return types.SimpleNamespace(get=lambda timeout=None: res)


class CoreShim:
    """What `modal.Cls.from_name("chike-core", "CoreQwen")()` returns."""

    def __init__(self, core):
        self.core = core
        self.generate = _Remote(self._generate)
        self.generate_many = _Remote(lambda jobs: [self._generate(j["messages"], j.get("json_schema"), j.get("max_tokens", 512)) for j in jobs])
        self.generate_batch = _Remote(self._batch)
        self.health = _Remote(lambda: {"app": "local-eval", "build": self.core.build, "model": "Qwen3-14B + v17 adapter"})

    def _batch(self, jobs):
        if self.core.generate_batch is None:                                        # no batching injected: sequential (still correct, slower)
            return [self._generate(j["messages"], j.get("json_schema"), j.get("max_tokens", 512)) for j in jobs]
        outs = self.core.generate_batch(jobs)
        self.core.calls += len(jobs)
        return [{"text": o["text"] if isinstance(o, dict) else o, "finish": "stop", "latency_s": None, "batch": len(jobs), "usage": {}, "model": "local", "build": self.core.build} for o in outs]

    def _generate(self, messages, json_schema=None, max_tokens=512):
        text = self.core._call(messages, json_schema, max_tokens)
        return {"text": text, "finish": "stop", "latency_s": self.core.last_latency_s, "usage": {}, "model": "local", "build": self.core.build}


class LocalModel:
    """What `modal.Cls.from_name("chike-inference", "ChikeModel")()` returns. `orch` is a real chike Orchestrator (engines, routing, guards) whose generation backend is the injected model."""

    def __init__(self, orch, core, retrieve_scored, card_scores=None, build="local-eval"):
        self.orch, self.core, self._rs, self._cs, self.build = orch, core, retrieve_scored, card_scores, build
        self.run = _Remote(self._run)
        self.run_v2 = _Remote(self._run_v2)
        self.scored_facts = _Remote(lambda q, top_k=4: self._rs(q, top_k))
        self.card_scores = _Remote(lambda q, items: self._cs(q, items))

    def _run(self, message, temperature=0.1):
        if not message or not message.strip():
            return {"error": "No message provided"}
        from chike.answer_trace import trace
        reply = self.orch.answer(message)
        out = {"reply": reply.text}
        out.update(trace(reply))
        return out

    def _run_v2(self, message, session=None, phrase=False, phrase_min_score=None, select=False, covers=False, cards=False):
        """The body of ChikeModel.run_v2 (chike-inference/modal_app.py), with the local core."""
        if not message or not message.strip():
            return {"error": "No message provided"}
        from chike.answer_trace import trace
        from chike.core_v2 import pipeline as v2pipe
        orch, rs, cs = self.orch, self._rs, self._cs

        class _Answerer:
            def answer(self_, q):
                reply = orch.answer(q)
                out = {"reply": reply.text}
                out.update(trace(reply))
                return out

            def is_fact(self_, q):
                try:
                    return bool(orch.classify(q)) and all(sq.kind == "fact" for sq in (orch.route(p) for p in orch.decompose(q)))
                except Exception:                                                   # noqa: BLE001
                    return False

            def n_parts(self_, q):
                return len(orch.decompose(q))

            def card_scores(self_, q, items):
                return cs(q, items)

            def retrieve(self_, q):
                return [str(t) for t, _s in rs(q, 3)]

            def retrieve_scored(self_, q):
                return [(str(t), float(s)) for t, s in rs(q, 4)]

            def guard_text(self_, q, text, facts):
                return orch.guard_text(q, text, facts)

        out = v2pipe.handle(message, session, core=self.core, answerer=_Answerer(), now=time.time(), phrase_enabled=bool(phrase), phrase_min_score=phrase_min_score,
                            select_enabled=bool(select), covers_enabled=bool(covers), cards_enabled=bool(cards))
        out["served_by"] = {"inference": self.build, "core": self.core.build}
        return out


def install(core, model=None):
    """Replace `modal` and `chike.core_v2.client.ModalCore` for THIS process. Returns the fake module."""
    shims = {("chike-core", "CoreQwen"): CoreShim(core)}
    if model is not None:
        shims[("chike-inference", "ChikeModel")] = model

    class _Cls:
        @staticmethod
        def from_name(app, cls, *a, **k):
            if (app, cls) not in shims:
                raise KeyError("local eval has no stand-in for %s/%s (a harness that needs it cannot run here)" % (app, cls))
            return lambda *x, **y: shims[(app, cls)]

    fake = types.ModuleType("modal")
    fake.Cls = _Cls
    fake.__local_eval__ = True
    sys.modules["modal"] = fake
    try:
        from chike.core_v2 import client as _client
        _client.ModalCore = lambda *a, **k: core
    except ImportError:
        pass
    return fake
