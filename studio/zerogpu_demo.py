#!/usr/bin/env python3
"""One bounded community ZeroGPU demo. No user media or private Drive URLs."""
import os
import shutil
import sys
from pathlib import Path

SPACE = "https://subodh92290-latentsync-h100.hf.space/"


def choose_endpoint(api):
    matches = []
    for name, info in api.get("named_endpoints", {}).items():
        params = info.get("parameters", [])
        components = [str(p.get("component", "")).lower() for p in params]
        returns = [str(p.get("component", "")).lower() for p in info.get("returns", [])]
        if components.count("video") == 1 and components.count("audio") == 1 and "video" in returns:
            matches.append((name, params))
    if len(matches) != 1:
        raise RuntimeError("Expected exactly one public video + audio -> video endpoint; stopped without render.")
    return matches[0]


def build_args(params, video, audio, file_handler):
    args = []
    for p in params:
        component = str(p.get("component", "")).lower()
        label = str(p.get("label", "")).lower()
        # Only known inputs; fail closed if the external schema changes.
        if component == "video":
            args.append({"video": file_handler(str(video))})
        elif component == "audio":
            args.append(file_handler(str(audio)))
        elif component == "textbox" and "link" in label:
            args.append("")
        elif component in ("slider", "number") and "step" in label:
            args.append(15)
        elif component in ("slider", "number") and "guidance" in label:
            args.append(1.5)
        elif component in ("slider", "number") and "seed" in label:
            args.append(1247)
        elif p.get("parameter_has_default") is True:
            args.append(p.get("parameter_default"))
        else:
            raise RuntimeError("Unrecognized required input; stopped without render.")
    return args


def output_file(value):
    if isinstance(value, dict):
        return output_file(value.get("video", value.get("path")))
    if isinstance(value, (tuple, list)):
        candidates = [output_file(v) for v in value]
        hits = [p for p in candidates if p is not None]
        return hits[0] if len(hits) == 1 else None
    if isinstance(value, str):
        p = Path(value)
        if p.is_file() and p.suffix.lower() in (".mp4", ".mov", ".webm"):
            return p
    return None


def main():
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise RuntimeError("Missing GitHub Actions secret HF_TOKEN. No GPU call was made.")
    from huggingface_hub import HfApi
    from gradio_client import Client, handle_file
    # Free personal account only; no paid plan or organization quota fallback.
    # Fail closed if account metadata is unavailable.
    identity = HfApi().whoami(token=token)
    if identity.get("type") != "user" or identity.get("isPro") is not False or identity.get("orgs") != [] or identity.get("canPay") is not False:
        raise RuntimeError("Cannot verify an unbilled personal Free account. Stopped before GPU request.")
    print("Verified Free personal account with no billing capability; one demo attempt.")
    client = Client(SPACE, headers={"X-HF-Authorization": "Bearer " + token},
                    verbose=False)
    name, params = choose_endpoint(client.view_api(return_format="dict", print_info=False))
    video = Path("work/free-demo/video.mp4")
    audio = Path("work/free-demo/audio.wav")
    if not video.is_file() or not audio.is_file():
        raise RuntimeError("Prepared ByteDance public sample not found.")
    args = build_args(params, video, audio, handle_file)
    print("Calling one community ZeroGPU endpoint; external implementation may differ from official weights.")
    result = client.predict(*args, api_name=name)
    output = output_file(result)
    if output is None:
        raise RuntimeError("Provider returned no downloaded video file.")
    target = Path("work/free-result/zerogpu-community-demo.mp4")
    target.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() != ".mp4":
        raise RuntimeError("Provider output was not MP4; inspect endpoint before continuing.")
    shutil.copyfile(output, target)
    print("Downloaded demo output; visual quality still needs human review.")


if __name__ == "__main__":
    try:
        main()
    except Exception as err:
        token = os.environ.get("HF_TOKEN")
        msg = str(err)
        if token:
            msg = msg.replace(token, "[redacted]")
        print(f"ZeroGPU demo stopped: {msg[:600]}", file=sys.stderr)
        sys.exit(1)
