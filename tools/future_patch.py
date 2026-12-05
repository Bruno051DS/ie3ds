#!/usr/bin/env python3
"""Future Patch: compact, verified binary updates (Python 3.9+, no dependencies)."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
import zipfile

BLOCK = 65536
COPY = struct.Struct("<QI")
LENGTH = struct.Struct("<I")
FORMAT = "future-delta-v1"


def digest_file(path):
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
            size += len(block)
    return size, h.hexdigest()


def new_output(path):
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"Output already exists: {path}")
    if not path.parent.is_dir():
        raise FileNotFoundError(f"Output directory does not exist: {path.parent}")
    return path


def publish(temp, destination):
    # Atomic no-clobber publication where supported; never replace an existing file.
    os.link(temp, destination)


def create(base, modified, patch):
    base, modified = Path(base), Path(modified)
    patch = new_output(patch)
    table = {}
    bh = hashlib.sha256()
    base_size = 0
    with base.open("rb") as f:
        for b in iter(lambda: f.read(BLOCK), b""):
            key = (len(b), hashlib.sha256(b).digest())
            table.setdefault(key, base_size)
            bh.update(b)
            base_size += len(b)
    th = hashlib.sha256()
    target_size = 0
    fd, temp = tempfile.mkstemp(dir=patch.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(temp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            with z.open("delta", "w", force_zip64=True) as d, modified.open("rb") as f:
                for b in iter(lambda: f.read(BLOCK), b""):
                    th.update(b)
                    target_size += len(b)
                    offset = table.get((len(b), hashlib.sha256(b).digest()))
                    if offset is not None:
                        d.write(b"C" + COPY.pack(offset, len(b)))
                    else:
                        d.write(b"D" + LENGTH.pack(len(b)) + b)
                d.write(b"E")
            manifest = dict(format=FORMAT, base_size=base_size, base_sha256=bh.hexdigest(),
                            target_size=target_size, target_sha256=th.hexdigest())
            z.writestr("manifest.json", json.dumps(manifest, indent=2))
        publish(temp, patch)
    finally:
        os.unlink(temp)
    return patch


def exact(f, n):
    data = f.read(n)
    if len(data) != n:
        raise ValueError("Patch is truncated or corrupt.")
    return data


def apply(base, patch, output):
    base, patch = Path(base), Path(patch)
    output = new_output(output)
    with zipfile.ZipFile(patch) as z:
        if z.getinfo("manifest.json").file_size > 16384:
            raise ValueError("Invalid patch manifest.")
        m = json.loads(z.read("manifest.json"))
        if m.get("format") != FORMAT:
            raise ValueError("Unsupported patch format.")
        for key in ("base_size", "target_size"):
            if type(m.get(key)) is not int or m[key] < 0:
                raise ValueError("Invalid patch size.")
        size, digest = digest_file(base)
        if (size, digest) != (m["base_size"], m["base_sha256"]):
            raise ValueError("Wrong base file or game revision (SHA-256 mismatch).")
        fd, temp = tempfile.mkstemp(dir=output.parent)
        os.close(fd)
        try:
            h = hashlib.sha256()
            written = 0
            with base.open("rb") as src, z.open("delta") as d, open(temp, "wb") as dst:
                while True:
                    kind = exact(d, 1)
                    if kind == b"E":
                        if d.read(1):
                            raise ValueError("Unexpected data after patch end.")
                        break
                    if kind == b"C":
                        offset, n = COPY.unpack(exact(d, COPY.size))
                        if offset + n > size:
                            raise ValueError("Invalid copy offset.")
                    elif kind == b"D":
                        n, = LENGTH.unpack(exact(d, LENGTH.size))
                    else:
                        raise ValueError("Invalid patch instruction.")
                    if not 0 < n <= BLOCK or written + n > m["target_size"]:
                        raise ValueError("Invalid patch block size.")
                    if kind == b"C":
                        src.seek(offset)
                        b = exact(src, n)
                    else:
                        b = exact(d, n)
                    dst.write(b)
                    h.update(b)
                    written += n
            if (written, h.hexdigest()) != (m["target_size"], m["target_sha256"]):
                raise ValueError("Output verification failed. No game file written.")
            publish(temp, output)
        finally:
            os.unlink(temp)
    return output


def apply_source(base, patch, output):
    """Accept a matching archive or read it from a supported game container."""
    with Path(base).open('rb') as f:
        f.seek(0x100)
        magic = f.read(4)
    if magic not in (b'NCSD', b'NCCH'):
        return apply(base, patch, output)
    with zipfile.ZipFile(patch) as z:
        if z.getinfo('manifest.json').file_size > 16384:
            raise ValueError('Invalid patch manifest.')
        manifest = json.loads(z.read('manifest.json'))
    container_path = manifest.get('container_path')
    title = manifest.get('title_id')
    if not isinstance(container_path, str) or not isinstance(title, str) or len(title) != 16:
        raise ValueError('This patch requires the exact base archive, not a game container.')
    from romfs_source import extract_root_file
    with tempfile.TemporaryDirectory() as temp:
        extracted = Path(temp)/'base-archive'
        extract_root_file(base, container_path, extracted, title)
        return apply(extracted, patch, output)


def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    import threading
    root = tk.Tk()
    root.title("Future Patch • 3DS")
    root.geometry("690x320")
    root.resizable(True, False)
    paths = [tk.StringVar() for _ in range(3)]
    labels = ("Gioco o archivio originale", "Patch (.futurepatch)", "Nuovo file mod / Output")
    panel = ttk.Frame(root, padding=18)
    panel.pack(fill="both", expand=True)
    panel.columnconfigure(1, weight=1)
    ttk.Label(panel, text="Future Patch", font=("Arial", 17, "bold")).grid(row=0, column=0, columnspan=3, sticky="w")
    ttk.Label(panel, text="Applica la patch a una copia. Il file originale resta intatto.").grid(row=1, column=0, columnspan=3, sticky="w", pady=(0, 12))

    def browse(i):
        if i == 2:
            base = Path(paths[0].get())
            filename = 'ie_b.fa' if base.suffix.lower() in ('.3ds', '.cci', '.cxi') else f"{base.stem}-future{base.suffix}"
            p = filedialog.asksaveasfilename(initialfile=filename)
        else:
            p = filedialog.askopenfilename()
        if p:
            paths[i].set(p)

    for i, label in enumerate(labels):
        ttk.Label(panel, text=label).grid(row=i+2, column=0, sticky="w", pady=4)
        ttk.Entry(panel, textvariable=paths[i]).grid(row=i+2, column=1, sticky="ew", padx=8)
        ttk.Button(panel, text="Sfoglia", command=lambda i=i: browse(i)).grid(row=i+2, column=2)
    status = tk.StringVar(value="Pronto")
    ttk.Label(panel, textvariable=status).grid(row=6, column=0, columnspan=3, sticky="w")

    def finish(err):
        button.config(state="normal")
        status.set("Errore" if err else "Completato ✓")
        if err:
            messagebox.showerror("Future Patch", err)
        else:
            messagebox.showinfo("Future Patch", "Patch applicata e SHA-256 verificato.\nPer la patch laboratorio: copia ie_b.fa nella cartella mod di Azahar,\n0004000000136C00/romfs/.")

    def start():
        values = [p.get().strip() for p in paths]
        if not all(values):
            messagebox.showwarning("Future Patch", "Seleziona tutti e tre i file.")
            return
        button.config(state="disabled")
        status.set("Verifica e applicazione in corso…")
        def worker():
            try:
                apply_source(*values)
            except Exception as e:
                error = str(e)
                root.after(0, lambda: finish(error))
            else:
                root.after(0, lambda: finish(None))
        threading.Thread(target=worker, daemon=True).start()

    button = ttk.Button(panel, text="Applica patch", command=start)
    button.grid(row=5, column=0, columnspan=3, sticky="ew", pady=14)
    root.mainloop()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command")
    c = sub.add_parser("create", help="Create patch from a base and modified file")
    c.add_argument("base")
    c.add_argument("modified")
    c.add_argument("patch")
    a = sub.add_parser("apply", help="Apply and verify patch")
    a.add_argument("base")
    a.add_argument("patch")
    a.add_argument("output")
    sub.add_parser("gui", help="Open graphical patcher")
    args = p.parse_args()
    try:
        if args.command == "create":
            print(create(args.base, args.modified, args.patch))
        elif args.command == "apply":
            print(apply_source(args.base, args.patch, args.output))
        else:
            gui()
    except (OSError, ValueError, KeyError, struct.error, zipfile.BadZipFile) as e:
        p.exit(1, f"Error: {e}\n")


if __name__ == "__main__":
    main()
