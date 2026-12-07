import os
import shutil


def copy_static_site(source_dir: str, dest_dir: str) -> None:
    if not os.path.exists(source_dir):
        raise ValueError("source directory does not exist")
    if os.path.exists(dest_dir):
        shutil.rmtree(dest_dir)
    os.mkdir(dest_dir)
    copy_dir_recur(source_dir, dest_dir)

def copy_dir_recur(current_source: str, current_dest: str) -> None:
    items = os.listdir(current_source)
    for item in items:
        src_path = os.path.join(current_source, item)
        dst_path = os.path.join(current_dest, item)

        if os.path.isfile(src_path):
            print(f"Copying file:{src_path} -> {dst_path}")
            shutil.copy(src_path, dst_path)
        elif os.path.isdir(src_path):
            print(f"Creating directory: {dst_path}")
            os.mkdir(dst_path)
            copy_dir_recur(src_path, dst_path)
        else:
            raise ValueError(f"{src_path} not recognized")
