import sys
import os
from pathlib import Path
from zlib import compress, decompress
import hashlib


def hash_object(file_name):
    content = Path(file_name).read_bytes()
    blob = (f"blob {len(content)}\0".encode()) + content
    hash = hashlib.sha1(blob)
    hex_digest = hash.hexdigest()
    blob_path = Path(f".git/objects/{hex_digest[:2]}/{hex_digest[2:]}")
    blob_path.parent.mkdir(parents=True, exist_ok=True)
    with open(blob_path, "wb") as f:
        f.write(compress(blob))
    return hash


def write_tree(dir_path: Path):
    tree_payload = b"\0"
    for object in sorted(dir_path.iterdir()):
        if object.name == ".git":
            continue
        if object.is_file():
            hash = hash_object(object).digest()
            payload = (f"100644 {object.name}\0").encode() + hash
        elif object.is_dir():
            hash = write_tree(object).digest()
            payload = (f"40000 {object.name}\0").encode() + hash
        else:
            raise RuntimeError("Unknown object type")
        tree_payload = tree_payload + payload

    tree = ((f"tree {len(tree_payload) - 1}").encode()) + tree_payload
    tree_hash = hashlib.sha1(tree)
    tree_path = Path(
        f".git/objects/{(tree_hash.hexdigest())[:2]}/{(tree_hash.hexdigest())[2:]}"
    )
    tree_path.parent.mkdir(parents=True, exist_ok=True)

    with open(tree_path, "wb") as f:
        f.write(compress(tree))
    return tree_hash


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the code below to pass the first stage

    command = sys.argv[1:]
    match command:
        case ["init"]:
            os.mkdir(".git")
            os.mkdir(".git/objects")
            os.mkdir(".git/refs")
            with open(".git/HEAD", "w") as f:
                f.write("ref: refs/heads/main\n")
            print("Initialized git directory")

        case ["cat-file", "-p", hash]:
            with open(f".git/objects/{hash[:2]}/{hash[2:]}", "rb") as f:
                blob = decompress(f.read())
            content = blob.split(b"\0")[1].decode("utf-8")
            print(content, end="")

        case ["hash-object", "-w", file_name]:
            hex_digest = hash_object(file_name).hexdigest()
            print(hex_digest, end="")

        case ["ls-tree", *args]:
            match command:
                case ["ls-tree", "--name-only", hash]:
                    with open(f".git/objects/{hash[:2]}/{hash[2:]}", "rb") as f:
                        tree_header, tree_contents = decompress(f.read()).split(
                            b"\0", 1
                        )
                    while tree_contents:
                        slice, tree_contents = tree_contents.split(b"\0", 1)
                        _, name = slice.split()
                        tree_contents = tree_contents[20:]
                        print(name.decode("utf-8"))
                case ["ls-tree", hash]:
                    pass

        case ["write-tree"]:
            hash = write_tree(Path("."))
            print(hash.hexdigest(), end="")

        case _:
            raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()