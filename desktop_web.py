"""Open the standalone TwinLitho dashboard in a desktop window."""
from pathlib import Path


def main():
    import webview

    dashboard = Path(__file__).with_name("TwinLitho.html").resolve()
    webview.settings["ALLOW_DOWNLOADS"] = True
    webview.create_window(
        "TwinLitho", str(dashboard), width=1500, height=960, min_size=(900, 620)
    )
    webview.start()


if __name__ == "__main__":
    main()
