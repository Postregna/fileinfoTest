import os
import datetime
from collections import defaultdict

def scan_directory(path):
    # initialize all stats we want to track
    stats = {
        "total_files": 0,
        "total_folders": 0,
        "total_size": 0,
        "largest_file": ("", 0),
        "smallest_file": ("", float("inf")),
        "newest_file": ("", 0),
        "oldest_file": ("", float("inf")),
        "file_types": defaultdict(int),      # counts files by extension
        "duplicates": defaultdict(list),      # tracks files with the same name
        "folder_sizes": defaultdict(int),     # tracks total size per folder
    }

    # walk through every subfolder and file in the given path
    for dirpath, dirnames, filenames in os.walk(path):
        # skip hidden folders (starting with .)
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        stats["total_folders"] += len(dirnames)

        for f in filenames:
            # skip hidden files (starting with .)
            if f.startswith("."):
                continue

            fp = os.path.join(dirpath, f)
            try:
                size = os.path.getsize(fp)           # file size in bytes
                modified = os.path.getmtime(fp)      # last modified timestamp
                ext = os.path.splitext(f)[1].lower() or "no extension"

                stats["total_files"] += 1
                stats["total_size"] += size
                stats["file_types"][ext] += 1        # count this extension
                stats["folder_sizes"][dirpath] += size
                stats["duplicates"][f].append(fp)    # log path under filename

                # update largest file if this one is bigger
                if size > stats["largest_file"][1]:
                    stats["largest_file"] = (fp, size)

                # update smallest file if this one is smaller
                if size < stats["smallest_file"][1]:
                    stats["smallest_file"] = (fp, size)

                # update newest file if this one was modified more recently
                if modified > stats["newest_file"][1]:
                    stats["newest_file"] = (fp, modified)

                # update oldest file if this one was modified longer ago
                if modified < stats["oldest_file"][1]:
                    stats["oldest_file"] = (fp, modified)

            except:
                # skip any files we cant access
                pass

    return stats


def print_report(path):
    # print header with path and current timestamp
    print("\n" + "=" * 55)
    print("   FOLDER INTELLIGENCE")
    print(f"   {path}")
    print(f"   {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    stats = scan_directory(path)

    # basic file and folder counts
    print(f"\n FILES & FOLDERS")
    print(f"  Total files:    {stats['total_files']}")
    print(f"  Total folders:  {stats['total_folders']}")

    # convert total size from bytes to megabytes
    size_mb = round(stats['total_size'] / (1024**2), 1)
    print(f"  Total size:     {size_mb} MB")

    # largest file — convert to MB
    print(f"\n LARGEST FILE")
    name = os.path.basename(stats['largest_file'][0])
    size = round(stats['largest_file'][1] / (1024**2), 1)
    print(f"  {name} — {size} MB")

    # smallest file — convert to KB
    print(f"\n SMALLEST FILE")
    name = os.path.basename(stats['smallest_file'][0])
    size = round(stats['smallest_file'][1] / 1024, 1)
    print(f"  {name} — {size} KB")

    # newest file — convert timestamp to readable date
    print(f"\n NEWEST FILE")
    name = os.path.basename(stats['newest_file'][0])
    dt = datetime.datetime.fromtimestamp(stats['newest_file'][1])
    print(f"  {name} — {dt.strftime('%Y-%m-%d %H:%M')}")

    # oldest file — convert timestamp to readable date
    print(f"\n OLDEST FILE")
    name = os.path.basename(stats['oldest_file'][0])
    dt = datetime.datetime.fromtimestamp(stats['oldest_file'][1])
    print(f"  {name} — {dt.strftime('%Y-%m-%d %H:%M')}")

    # file type breakdown — sorted by count, show top 8, with a bar chart
    print(f"\n FILE TYPES")
    sorted_types = sorted(stats['file_types'].items(),
                         key=lambda x: x[1], reverse=True)
    for ext, count in sorted_types[:8]:
        bar = "#" * min(count, 25)
        print(f"  {ext:<18} {bar} {count}")

    # biggest folders — sorted by size, show top 5
    print(f"\n BIGGEST FOLDERS")
    sorted_folders = sorted(stats['folder_sizes'].items(),
                           key=lambda x: x[1], reverse=True)
    for folder, size in sorted_folders[:5]:
        mb = round(size / (1024**2), 1)
        name = os.path.basename(folder) or folder
        print(f"  {name:<25} {mb} MB")

    # duplicate filenames — files with the same name in different locations
    print(f"\n DUPLICATE FILENAMES")
    dupes = {k: v for k, v in stats['duplicates'].items() if len(v) > 1}
    if dupes:
        for name, paths in list(dupes.items())[:5]:
            print(f"  {name} — found in {len(paths)} locations")
    else:
        print("  No duplicates found")

    print("\n" + "=" * 55 + "\n")


# run the report on the desktop by default
path = os.path.expanduser("~/Desktop")
print_report(path)