from pathlib import Path

from block_markdown import markdown_to_html_node


class MissingTitleError(Exception):
    pass


def extract_title(markdown: str) -> str:
    lines = markdown.split("\n")
    for line in lines:
        if line.startswith("# "):
            return line[2:].strip()
    raise MissingTitleError("No h1 header found in markdown")


def generate_page(
    from_path: str | Path,
    template_path: str | Path,
    dest_path: str | Path,
    basepath: str = "/",
) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    markdown_content = Path(from_path).read_text(encoding="utf-8")
    template_content = Path(template_path).read_text(encoding="utf-8")

    html_node = markdown_to_html_node(markdown_content)
    html_content = html_node.to_html()
    page_title = extract_title(markdown_content)

    full_html = template_content.replace("{{ Title }}", page_title)
    full_html = full_html.replace("{{ Content }}", html_content)
    full_html = full_html.replace('href="/', f'href="{basepath}')
    full_html = full_html.replace('src="/', f'src="{basepath}')

    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(full_html, encoding="utf-8")


def generate_pages_recursive(
    dir_path_content: str | Path,
    template_path: str | Path,
    dest_dir_path: str | Path,
    basepath: str = "/",
) -> None:
    for entry in Path(dir_path_content).iterdir():
        dest_path = Path(dest_dir_path) / entry.name

        if entry.is_file() and entry.suffix == ".md":
            generate_page(
                entry, template_path, dest_path.with_suffix(".html"), basepath
            )
        elif entry.is_dir():
            generate_pages_recursive(entry, template_path, dest_path, basepath)
