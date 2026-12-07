import unittest

from block_markdown import (
    BlockType,
    block_to_block_type,
    markdown_to_blocks,
    markdown_to_html_node,
)


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks_multiple_blocks(self):
        md = """
# This is a heading

This is a paragraph of text. It has some **bold** and _italic_ words inside of it.

- This is the first list item in a list block
- This is a list item
- This is another list item
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "# This is a heading",
                "This is a paragraph of text. It has some **bold** and _italic_ words inside of it.",
                "- This is the first list item in a list block\n- This is a list item\n- This is another list item",
            ],
        )

    def test_markdown_to_blocks_extra_blank_lines(self):
        md = "First paragraph\n\n\n\nSecond paragraph\n\n\nThird block"
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "First paragraph",
                "Second paragraph",
                "Third block",
            ],
        )

    def test_markdown_to_blocks_leading_and_trailing_whitespace(self):
        md = "\n\n   # Heading with spaces   \n\n   Paragraph with trailing spaces   \n\n\n"
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "# Heading with spaces",
                "Paragraph with trailing spaces",
            ],
        )

    def test_markdown_to_blocks_empty_or_whitespace_only(self):
        self.assertEqual(markdown_to_blocks(""), [])
        self.assertEqual(markdown_to_blocks("   \n\n  \n\n  "), [])

class TestBlockToBlockType(unittest.TestCase):
    def test_headings(self):
        self.assertEqual(block_to_block_type("# Heading 1"), BlockType.HEADING)
        self.assertEqual(block_to_block_type("### Heading 3"), BlockType.HEADING)
        self.assertEqual(block_to_block_type("###### Heading 6"), BlockType.HEADING)
        # Missing space after # should fall back to paragraph
        self.assertEqual(block_to_block_type("#NoSpace"), BlockType.PARAGRAPH)
        # More than 6 #'s should fall back to paragraph
        self.assertEqual(block_to_block_type("####### Too many"), BlockType.PARAGRAPH)

    def test_code_block(self):
        code_block = "```\nprint('hello')\nx = 1 + 2\n```"
        self.assertEqual(block_to_block_type(code_block), BlockType.CODE)

    def test_quote_block(self):
        quote_block = "> First quote line\n> Second quote line"
        self.assertEqual(block_to_block_type(quote_block), BlockType.QUOTE)

        # If one line is missing >, it's a paragraph rather than a full quote block
        mixed_block = "> First line\nNot a quote line"
        self.assertEqual(block_to_block_type(mixed_block), BlockType.PARAGRAPH)

    def test_unordered_list(self):
        ul_block = "- Item one\n- Item two\n- Item three"
        self.assertEqual(block_to_block_type(ul_block), BlockType.UNORDERED_LIST)

        # Missing space after - should not count as unordered list
        bad_ul = "-Item without space"
        self.assertEqual(block_to_block_type(bad_ul), BlockType.PARAGRAPH)

    def test_ordered_list(self):
        ol_block = "1. First item\n2. Second item\n3. Third item"
        self.assertEqual(block_to_block_type(ol_block), BlockType.ORDERED_LIST)

        # Must start at 1 and increment sequentially
        wrong_start = "2. Starts at two\n3. Three"
        self.assertEqual(block_to_block_type(wrong_start), BlockType.PARAGRAPH)

        skipped_num = "1. First\n3. Skipped two"
        self.assertEqual(block_to_block_type(skipped_num), BlockType.PARAGRAPH)

    def test_paragraphs(self):
        self.assertEqual(
            block_to_block_type("Just a normal paragraph of text."),
            BlockType.PARAGRAPH,
        )
        self.assertEqual(
            block_to_block_type("Line one of paragraph\nLine two of paragraph"),
            BlockType.PARAGRAPH,
        )

class TestMarkdownToHTMLNode(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_headings(self):
        md = """
# Heading 1

### Heading **3** with bold
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>Heading 1</h1><h3>Heading <b>3</b> with bold</h3></div>",
        )

    def test_code_block(self):
        fence = "`" * 3
        md = (
            f"\n{fence}\n"
            "This is text that _should_ remain\n"
            "the **same** even with inline stuff\n"
            f"{fence}\n"
        )
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_quote_block(self):
        md = """
> This is a **quote**
> with multiple lines
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><blockquote>This is a <b>quote</b>\nwith multiple lines</blockquote></div>",
        )

    def test_unordered_list(self):
        md = """
- First item with **bold**
- Second item with _italic_
- Third item
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>First item with <b>bold</b></li><li>Second item with <i>italic</i></li><li>Third item</li></ul></div>",
        )

    def test_ordered_list(self):
        md = """
1. First step
2. Second step with `code`
3. Third step
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ol><li>First step</li><li>Second step with <code>code</code></li><li>Third step</li></ol></div>",
        )


if __name__ == "__main__":
    unittest.main()
