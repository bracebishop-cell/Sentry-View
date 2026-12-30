"""Create the repository and push only the listed public project files."""

import getpass
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

OWNER = "bracebishop-cell"
NAME = "Camera-System"


def main():
    os.chdir(Path(__file__).resolve().parent)
    if not shutil.which("git") or not shutil.which("gh"):
        raise SystemExit("Install Git and GitHub CLI first.")
    env = os.environ.copy()
    env["GH_HOST"] = "github.com"
    env["GH_TOKEN"] = (
        env.get("GH_TOKEN")
        or env.get("GITHUB_TOKEN")
        or getpass.getpass("Existing GitHub token (hidden): ").strip()
    )
    if not env["GH_TOKEN"]:
        raise SystemExit("No token supplied.")

    def run(*args, cwd=None):
        return subprocess.check_output(args, cwd=cwd, env=env, text=True).strip()

    if run("gh", "api", "user", "--jq", ".login").lower() != OWNER:
        raise SystemExit("Wrong GitHub account.")
    print(
        f"Create public repository {OWNER}/{NAME}, push main and start the release workflow."
    )
    if input("Type PUBLISH to continue: ") != "PUBLISH":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for file in (
            "README.md",
            "hacs.json",
            ".gitignore",
            ".github/workflows/release.yml",
            "tests/smoke.py",
            "publish.py",
            *[
                "custom_components/camera_system/" + f
                for f in (
                    "__init__.py",
                    "binary_sensor.py",
                    "config_flow.py",
                    "entity.py",
                    "runtime.py",
                    "sensor.py",
                    "settings.py",
                    "switch.py",
                    "manifest.json",
                    "strings.json",
                    "translations/en.json",
                    "frontend/panel.js",
                )
            ],
        ):
            target = root / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)

        def git(*args):
            return run(
                "git",
                "-c",
                "credential.helper=",
                "-c",
                "credential.helper=!gh auth git-credential",
                *args,
                cwd=root,
            )

        git("init", "-b", "main")
        git("add", ".")
        git(
            "-c",
            "user.name=" + OWNER,
            "-c",
            "user.email=" + OWNER + "@users.noreply.github.com",
            "commit",
            "-m",
            "Release Camera System 5.0.0",
        )
        run(
            "gh",
            "api",
            "--method",
            "POST",
            "user/repos",
            "-f",
            "name=" + NAME,
            "-F",
            "private=false",
            "-f",
            "description=Four-camera Frigate sidebar for Home Assistant",
        )
        git("push", f"https://github.com/{OWNER}/{NAME}.git", "main")
        print(f"https://github.com/{OWNER}/{NAME}/actions")


if __name__ == "__main__":
    main()
