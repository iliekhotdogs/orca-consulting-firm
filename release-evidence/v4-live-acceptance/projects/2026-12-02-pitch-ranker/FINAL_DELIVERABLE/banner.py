"""CLI banner for Hackathon Pitch Ranker."""

BANNER_TITLE = "Hackathon Pitch Ranker"


def render_banner() -> str:
    return f"# {BANNER_TITLE}"


if __name__ == "__main__":
    print(render_banner())
