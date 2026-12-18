# Copy finished videos into docs/videos (served by GitHub Pages) and keep docs/videos/index.json up to date
import glob, os, json, shutil, datetime

SRC = "out"
DEST = os.path.join("docs", "videos")
IDX = os.path.join(DEST, "index.json")

def main():
    os.makedirs(DEST, exist_ok=True)
    items = json.load(open(IDX, encoding="utf-8")) if os.path.exists(IDX) else []
    known = {i["file"] for i in items}
    for f in sorted(glob.glob(os.path.join(SRC, "*-subtitled.mp4"))):
        name = os.path.basename(f)
        shutil.copy2(f, os.path.join(DEST, name))
        if name not in known:
            items.append({
                "file": name,
                "title": name.replace("-subtitled.mp4", "").replace("_", " "),
                "added": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
                "size_mb": round(os.path.getsize(f) / 1048576, 1),
            })
    items.sort(key=lambda x: x["added"], reverse=True)
    json.dump(items, open(IDX, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("published, total in index:", len(items))

if __name__ == "__main__":
    main()
