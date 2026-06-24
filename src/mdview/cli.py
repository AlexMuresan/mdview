import sys
import argparse
from pathlib import Path
from mdview.app import MdViewApp

def main():
    parser = argparse.ArgumentParser(description="mdview - a terminal Markdown reader/editor")
    parser.add_argument("path", nargs="?", default=".", help="The file or directory to open")
    args = parser.parse_args()

    target_path = Path(args.path).resolve()

    if not target_path.exists():
        print(f"Error: {target_path} does not exist.")
        sys.exit(1)

    if target_path.is_file():
        # For now, just use the parent as root and set current_file
        root_path = target_path.parent
        app = MdViewApp(root_path=root_path)
        app.state.current_file = target_path
    else:
        # It's a directory
        app = MdViewApp(root_path=target_path)

    app.run()

if __name__ == "__main__":
    main()
