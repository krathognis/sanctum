from pathlib import Path
import frontmatter
from config import settings


class ObsidianVault:
    def __init__(self, vault_path: str | None = None):
        self.root = Path(vault_path or settings.vault_path)

    def _resolve(self, relative_path: str) -> Path:
        path = self.root / relative_path
        if not path.suffix:
            path = path.with_suffix(".md")
        return path

    def read(self, relative_path: str) -> dict | None:
        path = self._resolve(relative_path)
        if not path.exists():
            return None
        post = frontmatter.load(str(path))
        return {"path": relative_path, "metadata": post.metadata, "content": post.content}

    def write(self, relative_path: str, content: str, metadata: dict | None = None) -> None:
        path = self._resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        post = frontmatter.Post(content, **(metadata or {}))
        path.write_text(frontmatter.dumps(post), encoding="utf-8")

    def list_notes(self, folder: str = "") -> list[str]:
        base = self.root / folder
        if not base.exists():
            return []
        return [
            str(p.relative_to(self.root))
            for p in base.rglob("*.md")
            if not p.name.startswith("_") and ".obsidian" not in p.parts
        ]

    def search(self, query: str, folder: str = "") -> list[dict]:
        q = query.lower()
        results = []
        for note_path in self.list_notes(folder):
            note = self.read(note_path)
            if note and (q in note["content"].lower() or q in str(note["metadata"]).lower()):
                # Return excerpt around first match rather than full content
                idx = note["content"].lower().find(q)
                excerpt = note["content"][max(0, idx - 100) : idx + 200] if idx >= 0 else ""
                results.append({
                    "path": note_path,
                    "metadata": note["metadata"],
                    "excerpt": excerpt,
                })
        return results


vault = ObsidianVault()
