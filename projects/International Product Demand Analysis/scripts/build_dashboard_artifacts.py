"""Publish an integrity manifest for precomputed analytical artifacts."""
from __future__ import annotations

import argparse

from src.artifacts import build_manifest, load_manifest
from src.common import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', choices=['uci', 'thelook'], default='uci')
    args = parser.parse_args()
    directory = ROOT / 'results' / args.dataset
    manifest = build_manifest(directory)
    load_manifest(directory)
    print(f"Verified {len(manifest['files'])} {args.dataset} artifacts; configuration {manifest['config_id'][:12]}.")


if __name__ == '__main__':
    main()
