#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = []
# ///


import pathlib
import subprocess


def main() -> None:
    crates = pathlib.Path("target/lintcheck/sources")
    clippy = pathlib.Path("target/release/cargo-clippy")
    if not crates.is_dir():
        print("Lintcheck crates not found, downloading them")
        _ = subprocess.run(["cargo", "lintcheck"], capture_output=False, check=True)
    if not clippy.is_file():
        print("Release clippy binary not found, compiling one")
        _ = subprocess.run(
            ["cargo", "build", "--release"], capture_output=False, check=True
        )

    lib_path = (
        str(
            subprocess.run(
                ["rustc", "--print=sysroot"], capture_output=True, check=True
            ).stdout
        )
        + "/lib"
    )

    for crate in crates.glob("*/"):
        _ = subprocess.run(
            ["valgrind", "--tool=callgrind", "--trace-children=yes", str(clippy)],
            env={"CARGO_TARGET_DIR": "/tmp/m2", "LD_LIBRARY_PATH": lib_path},
            capture_output=False,
            check=True,
        )
        print(f"{crate}")


if __name__ == "__main__":
    main()
