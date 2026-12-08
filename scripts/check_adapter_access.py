# -*- coding: utf-8 -*-
"""ACCESS CHECK (no GPU, no deploy): can the Modal secret `huggingface-secret` (the one chike-core mounts) READ the private adapter repo? A metadata call only (model_info + the LFS oid of the adapter file); runs as an
ephemeral CPU Modal function. Prints booleans, the repo head sha, file names and the adapter's sha256 from the Hub; NEVER the token or any part of it.
    python scripts/check_adapter_access.py [repo] [revision]"""
import json
import os
import sys

import modal

REPO_DEFAULT = "prospAprospA007/africa-giants-adapter-v17"
app = modal.App("chike-adapter-access-check")


@app.function(image=modal.Image.debian_slim(python_version="3.11").pip_install("huggingface_hub"), secrets=[modal.Secret.from_name("huggingface-secret")], timeout=120)
def check(repo, revision=None):
    from huggingface_hub import HfApi
    from huggingface_hub.utils import HfHubHTTPError
    names = [n for n in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HUGGINGFACE_TOKEN") if os.environ.get(n)]
    out = {"secret_env_names_present": names, "repo": repo, "can_read": False}
    if not names:
        out["why"] = "the secret exposes none of HF_TOKEN / HUGGING_FACE_HUB_TOKEN / HUGGINGFACE_TOKEN: chike-core reads HF_TOKEN, so rename the key in the Modal secret"
        return out
    tok = os.environ[names[0]]
    api = HfApi(token=tok)
    try:
        who = api.whoami()
        out["token_owner_type"] = who.get("type")
        out["token_role"] = (who.get("auth") or {}).get("accessToken", {}).get("role")
        out["token_fine_grained"] = bool(((who.get("auth") or {}).get("accessToken") or {}).get("fineGrained"))
    except Exception as e:                                                              # noqa: BLE001
        out["whoami_error"] = type(e).__name__
    try:
        info = api.model_info(repo, revision=revision, files_metadata=True)
        out.update(can_read=True, private=info.private, head_sha=info.sha, files=sorted(s.rfilename for s in info.siblings)[:40],
                   adapter_model_sha256=next((s.lfs.sha256 for s in info.siblings if s.rfilename == "adapter_model.safetensors" and s.lfs), None),
                   has_final_adapter=any(s.rfilename == "adapter_model.safetensors" for s in info.siblings), has_checkpoints=any(s.rfilename.startswith("checkpoints/") for s in info.siblings))
    except HfHubHTTPError as e:
        out["http_status"] = getattr(e.response, "status_code", None)
        out["why"] = {401: "the token is invalid or expired", 403: "the token is valid but NOT allowed to read this repo (a fine-grained token must list the repo with read access)", 404: "the repo does not exist or the token cannot see it (private repos answer 404 to an unauthorised token)"}.get(out["http_status"], type(e).__name__)
    except Exception as e:                                                              # noqa: BLE001
        out["why"] = type(e).__name__
    return out


if __name__ == "__main__":
    repo = sys.argv[1] if len(sys.argv) > 1 else REPO_DEFAULT
    rev = sys.argv[2] if len(sys.argv) > 2 else None
    with modal.enable_output():
        with app.run():
            res = check.remote(repo, rev)
    print(json.dumps(res, indent=1))
    sys.exit(0 if res.get("can_read") else 1)
