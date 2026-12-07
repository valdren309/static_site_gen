import sys
from file_ops import copy_static_site
from page_generator import generate_pages_recursive

dir_path_static = "./static"
dir_path_docs = "./docs"
dir_path_content = "./content"
template_path = "./template.html"


def main():
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"

    print("Deleting docs directory and copying static files...")
    copy_static_site(dir_path_static, dir_path_docs)

    print("Generating pages...")
    generate_pages_recursive(
        dir_path_content, template_path, dir_path_docs, basepath
    )


if __name__ == "__main__":
    main()
