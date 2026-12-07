from enum import Enum

from htmlnode import LeafNode, ParentNode
from inline_markdown import text_to_textnodes
from textnode import (
    text_node_to_html_node,
)


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def block_to_block_type(block: str) -> BlockType:
    lines = block.split("\n")

    if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING

    if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return BlockType.CODE

    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    is_ordered = True
    for i, line in enumerate(lines):
        expected_prefix = f"{i + 1}. "
        if not line.startswith(expected_prefix):
            is_ordered = False
            break
    if is_ordered:
        return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH

def markdown_to_blocks(markdown: str) -> list[str]:
    raw_blocks = markdown.split("\n\n")
    blocks = []
    for raw_block in raw_blocks:
        cleaned = raw_block.strip()
        if cleaned:
            blocks.append(cleaned)
    return blocks

def text_to_children(text: str) -> list:
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html_node(tn) for tn in text_nodes]


def markdown_to_html_node(markdown: str):
    blocks = markdown_to_blocks(markdown)
    children = []

    for block in blocks:
        block_type = block_to_block_type(block)

        if block_type == BlockType.PARAGRAPH:
            normalized = " ".join(line.strip() for line in block.split("\n"))
            children.append(ParentNode("p", text_to_children(normalized)))

        elif block_type == BlockType.HEADING:
            level = 0
            while level < len(block) and block[level] == "#":
                level += 1
            heading_text = block[level + 1 :]
            children.append(ParentNode(f"h{level}", text_to_children(heading_text)))

        elif block_type == BlockType.CODE:
            lines = block.split("\n")
            # Drop opening ```... line and closing ``` line
            code_text = "\n".join(lines[1:-1]) + "\n"
            code_node = LeafNode("code", code_text)
            children.append(ParentNode("pre", [code_node]))

        elif block_type == BlockType.QUOTE:
            quote_lines = []
            for line in block.split("\n"):
                stripped = line.lstrip(">").lstrip(" ")
                quote_lines.append(stripped)
            quote_text = "\n".join(quote_lines)
            children.append(ParentNode("blockquote", text_to_children(quote_text)))

        elif block_type == BlockType.UNORDERED_LIST:
            li_nodes = []
            for line in block.split("\n"):
                item_text = line[2:]
                li_nodes.append(ParentNode("li", text_to_children(item_text)))
            children.append(ParentNode("ul", li_nodes))

        elif block_type == BlockType.ORDERED_LIST:
            li_nodes = []
            for line in block.split("\n"):
                # Strip leading "<number>. " prefix
                _, item_text = line.split(". ", 1)
                li_nodes.append(ParentNode("li", text_to_children(item_text)))
            children.append(ParentNode("ol", li_nodes))

    return ParentNode("div", children)
