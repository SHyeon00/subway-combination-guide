"""공개 주소가 정해지면 canonical, JSON-LD, sitemap, robots를 갱신합니다."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("origin", help="예: https://your-project.vercel.app")
args = parser.parse_args()
origin = args.origin.rstrip("/")
parts = urlsplit(origin)
if parts.scheme != "https" or not parts.netloc or parts.path or parts.query or parts.fragment or parts.username:
    parser.error("경로 없는 HTTPS 공개 주소를 입력하세요.")

names = ["index", "combos", "ingredients", "guide", "sources"]
for name in names:
    path = root / (name + ".html")
    content = path.read_text()
    page_url = origin + ("/" if name == "index" else "/" + name + ".html")
    content = re.sub(r'<!-- 공개 주소 확정 후 canonical과 절대 URL을 설정합니다\. -->\s*', '', content)
    content = re.sub(r'<link rel="canonical"[^>]*>\s*', '', content)
    content = content.replace('</head>', '<link rel="canonical" href="' + page_url + '">\n</head>')
    def update(match):
        obj = json.loads(match.group(2))
        for node in obj["@graph"]:
            if node["@type"] in ("WebSite", "WebPage"):
                node["url"] = page_url
            if node["@type"] == "BreadcrumbList":
                for item in node["itemListElement"]:
                    item["item"] = origin + ("/" if item["position"] == 1 else "/" + name + ".html")
            if node["@type"] == "ItemList":
                for item in node["itemListElement"]:
                    item["url"] = origin + "/combos.html#" + item["url"].split("#", 1)[1]
        return match.group(1) + json.dumps(obj, ensure_ascii=False, indent=2) + match.group(3)
    content = re.sub(r'(<script type="application/ld\+json">\s*)(.*?)(\s*</script>)', update, content, flags=re.S)
    path.write_text(content)
(root / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: " + origin + "/sitemap.xml\n")
urls = [origin + ("/" if n == "index" else "/" + n + ".html") for n in names]
(root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>' + escape(u) + '</loc></url>\n' for u in urls) + '</urlset>\n')
print("5페이지 주소와 sitemap.xml, robots.txt를 갱신했습니다.")
