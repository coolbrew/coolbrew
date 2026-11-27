import requests

from icons import ICONS

SKIP_LANGUAGES = ["Jupyter Notebook"]

def fetch_github_languages(username, token):
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
          nodes {
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
          }
        }
      }
    }
    """
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        "https://api.github.com/graphql",
        json={"query": query, "variables": {"login": username}},
        headers=headers,
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()

    if "errors" in data:
        raise RuntimeError()

    lang_totals = {}
    repos = data["data"]["user"]["repositories"]["nodes"]

    for repo in repos:
        for edge in repo["languages"]["edges"]:
            lang_name = edge["node"]["name"]
            size = edge["size"]
            gh_color = edge["node"]["color"] or "#6e7681"

            if lang_name in SKIP_LANGUAGES:
                continue

            if lang_name not in ICONS:
                if "Others" not in lang_totals:
                    lang_totals["Others"] = {
                        "name": "Others",
                        "value": 0,
                        "color": "#6e7681",
                        "icon_path": None,
                    }
                lang_totals["Others"]["value"] += size
                continue

            if lang_name not in lang_totals:
                lang_totals[lang_name] = {
                    "name": lang_name,
                    "value": 0,
                    "color": ICONS[lang_name].get("color") or gh_color,
                    "icon_path": ICONS[lang_name]["path"],
                }
            lang_totals[lang_name]["value"] += size

    return list(lang_totals.values())
