import sys
import os
import zlib

def cat_file(args):
    if len(args) != 2 or args[0] != "-p":
        raise RuntimeError("Usage: cat-file -p <object>")

    object_hash = args[1]
    path = os.path.join(".git", "objects", object_hash[:2], object_hash[2:])
    with open(path, "rb") as f:
        data = zlib.decompress(f.read())

    header, _, content = data.partition(b"\0")
    obj_type, _, _size = header.partition(b" ")
    if obj_type != b"blob":
        raise RuntimeError(f"Unsupported object type: {obj_type!r}")

    sys.stdout.buffer.write(content)
    sys.stdout.buffer.flush()

def main():
    print("Logs from the program will appear here!", file=sys.stderr)

    command = sys.argv[1]
    if command == "init":
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD", "w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
    elif command == "cat-file":
        cat_file(sys.argv[2:])
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()
