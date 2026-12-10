# -*- coding: utf-8 -*-
"""Thin client for the chike-core app (self-hosted Qwen on Modal). The ONLY thing here that talks to another app; no message text leaves Modal.

understand() / phrase() raise on any failure or timeout -- the pipeline turns that into `fallback_v1` (never silence). The call is spawned and awaited with a timeout so a cold start
(measured ~205 s) cannot hold a message forever.
"""
import os
import time

DEFAULT_TIMEOUT_S = float(os.environ.get("CORE_UNDERSTAND_TIMEOUT_S", "300"))


def check_adapter_dependency(served_adapter):
    """THE HARD DEPENDENCY, ENFORCED ON EVERY CALL (founder, 2026-12-08/09): the short prompts and the v17 adapter ship TOGETHER, never one without the other. The core stamps every result with the adapter revision it used
    (None = none loaded). With the adapter-prompts flag on the result MUST come from an adapter; with it off it must NOT. Either mismatch raises, and the pipeline turns any core failure into `fallback_v1` (the 8B answers; never
    silence), so a half-deployed window cannot reach a participant. The check reads the SAME flag the prompt builders read (`frame.adapter_prompts_enabled`)."""
    from chike.core_v2 import frame
    want = bool(frame.adapter_prompts_enabled())
    have = bool(served_adapter)
    if want != have:
        raise RuntimeError("adapter/prompt mismatch: the short-prompts flag is %s but the core served %s" % ("on" if want else "off", "with an adapter" if have else "without an adapter"))


class ModalCore:
    def __init__(self, app_name=None, cls_name="CoreQwen", timeout_s=None):
        self.app_name = app_name or os.environ.get("CHIKE_CORE_APP", "chike-core")
        self.cls_name = cls_name
        self.timeout_s = DEFAULT_TIMEOUT_S if timeout_s is None else timeout_s
        self._inst = None
        self.last_latency_s = None
        self.last_build = None                   # the chike-core build that produced the last result (None when the core predates the stamp)
        self.last_adapter = None                 # the pinned adapter revision the core says it served the last result with (None = no adapter loaded)

    def _instance(self):
        if self._inst is None:
            import modal
            self._inst = modal.Cls.from_name(self.app_name, self.cls_name)()
        return self._inst

    def _call(self, messages, schema, max_tokens):
        t0 = time.time()
        fc = self._instance().generate.spawn(messages, schema, max_tokens)
        out = fc.get(timeout=self.timeout_s)
        self.last_latency_s = round(time.time() - t0, 3)
        self.last_build = out.get("build") if isinstance(out, dict) else None
        self.last_adapter = out.get("adapter") if isinstance(out, dict) else None
        check_adapter_dependency(self.last_adapter)
        from chike import think_guard
        if think_guard.has_think(out["text"]):                                   # a reasoning leak is a model failure: the pipeline falls back (never silence, never the leak)
            think_guard.refuse(out["text"])
            raise RuntimeError("think_leak: the core reply carries a <think> tag")
        return out["text"]

    def understand(self, messages, schema):
        return self._call(messages, schema, 400)

    def phrase(self, messages, max_tokens):
        return self._call(messages, None, max_tokens)

    def phrase_json(self, messages, schema, max_tokens):
        """The PHRASE step's call (chike/core_v2/phrase.py): GUIDED JSON ({covers, answer, authority}), so 'the facts do not answer this' is a boolean the model must set, not prose, and the authority is an enum."""
        return self._call(messages, schema, max_tokens)
