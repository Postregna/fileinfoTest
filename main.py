import os
import datetime
from collections import defaultdict

def scan_directory(path):
    stats = {
        "total_files": 0,
        "total_folders": 0,
        "total_size": 0,
        "largest_file": ("", 0),
        "smallest_file": ("", float("inf")),
        "newest_file": ("", 0),
        "oldest_file": ("", float("inf")),
        "file_types": defaultdict(int),
        "duplicates": defaultdict(list),
        "folder_sizes": defaultdict(int),
    }

    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        stats["total_folders"] += len(dirnames)
        for f in filenames:
            if f.startswith("."):
                continue
            fp = os.path.join(dirpath, f)
            try:
                size = os.path.getsize(fp)
                modified = os.path.getmtime(fp)
                ext = os.path.splitext(f)[1].lower() or "no extension"
                stats["total_files"] += 1
                stats["total_size"] += size
                stats["file_types"][ext] += 1
                stats["folder_sizes"][dirpath] += size
                stats["duplicates"][f].append(fp)

                if size > stats["largest_file"][1]:
                    stats["largest_file"] = (fp, size)
                if size < stats["smallest_file"][1]:
                    stats["smallest_file"] = (fp, size)
                if modified > stats["newest_file"][1]:
                    stats["newest_file"] = (fp, modified)
                if modified < stats["oldest_file"][1]:
                    stats["oldest_file"] = (fp, modified)
            except:
                pass

    return stats

def print_report(path):
    print("\n" + "=" * 55)
    print("   SOL FOLDER INTELLIGENCE")
    print(f"   {path}")
    print(f"   {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    stats = scan_directory(path)

    print(f"\n FILES & FOLDERS")
    print(f"  Total files:    {stats['total_files']}")
    print(f"  Total folders:  {stats['total_folders']}")
    
    size_mb = round(stats['total_size'] / (1024**2), 1)
    print(f"  Total size:     {size_mb} MB")

    print(f"\n LARGEST FILE")
    name = os.path.basename(stats['largest_file'][0])
    size = round(stats['largest_file'][1] / (1024**2), 1)
    print(f"  {name} — {size} MB")

    print(f"\n SMALLEST FILE")
    name = os.path.basename(stats['smallest_file'][0])
    size = round(stats['smallest_file'][1] / 1024, 1)
    print(f"  {name} — {size} KB")

    print(f"\n NEWEST FILE")
    name = os.path.basename(stats['newest_file'][0])
    dt = datetime.datetime.fromtimestamp(stats['newest_file'][1])
    print(f"  {name} — {dt.strftime('%Y-%m-%d %H:%M')}")

    print(f"\n OLDEST FILE")
    name = os.path.basename(stats['oldest_file'][0])
    dt = datetime.datetime.fromtimestamp(stats['oldest_file'][1])
    print(f"  {name} — {dt.strftime('%Y-%m-%d %H:%M')}")

    print(f"\n FILE TYPES")
    sorted_types = sorted(stats['file_types'].items(),
                         key=lambda x: x[1], reverse=True)
    for ext, count in sorted_types[:8]:
        bar = "#" * min(count, 25)
        print(f"  {ext:<18} {bar} {count}")

    print(f"\n BIGGEST FOLDERS")
    sorted_folders = sorted(stats['folder_sizes'].items(),
                           key=lambda x: x[1], reverse=True)
    for folder, size in sorted_folders[:5]:
        mb = round(size / (1024**2), 1)
        name = os.path.basename(folder) or folder
        print(f"  {name:<25} {mb} MB")

    print(f"\n DUPLICATE FILENAMES")
    dupes = {k: v for k, v in stats['duplicates'].items() if len(v) > 1}
    if dupes:
        for name, paths in list(dupes.items())[:5]:
            print(f"  {name} — found in {len(paths)} locations")
    else:
        print("  No duplicates found")

    print("\n" + "=" * 55 + "\n")

path = os.path.expanduser("~/Desktop")
print_report(path)