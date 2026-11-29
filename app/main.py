import sys
import os
import zlib
import hashlib

from pathlib import Path


def get_file_path(hash_file):
    return f".git/objects/{hash_file[0:2]}/{hash_file[2:]}"


def decode_blob(data):
    return data.decode("utf-8").split("\0")[-1]


def get_blob_data(compression):
    decompressed_data = zlib.decompress(compression)
    final_data = decode_blob(decompressed_data)
    return final_data


def set_blob_contents(file_path):
    data = file_path.read_bytes()
    return f"blob {len(data)}\0".encode() + data


def get_sanitized_path(text_sha1):
    write_path = Path(get_file_path(text_sha1)).resolve()
    return write_path


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    command = sys.argv[1]
    if command == "init":
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD", "w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
    elif command == "cat-file":
        flag, hash_file = sys.argv[2], sys.argv[3]
        with open(get_file_path(hash_file), "rb") as f:
            compressed = f.read()
            final_data = get_blob_data(compressed)
            print(final_data, end="")
    elif command == "hash-object":
        flag, file_path = sys.argv[2], Path(sys.argv[3]).resolve()
        data = set_blob_contents(file_path)
        sha1_object = hashlib.sha1(data)
        text_sha1 = sha1_object.hexdigest()
        if flag == "-w":
            blob_path = get_sanitized_path(text_sha1)
            blob_path.parent.mkdir(parents=True, exist_ok=True)
            blob_path.write_bytes(zlib.compress(data))
        print(text_sha1)

    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()