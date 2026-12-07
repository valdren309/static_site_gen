import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)
from textnode import TextNode, TextType


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_delim_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_delim_bold(self):
        node = TextNode("This is text with a **bolded** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_delim_bold_double(self):
        node = TextNode(
            "This is text with a **bolded** word and **another**",
            TextType.TEXT,
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
        )

    def test_delim_italic(self):
        node = TextNode("This is text with an _italic_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_delim_bold_at_start_and_adjacent(self):
        node = TextNode("**one****two** and end", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("one", TextType.BOLD),
                TextNode("two", TextType.BOLD),
                TextNode(" and end", TextType.TEXT),
            ],
        )

    def test_non_text_nodes_pass_through(self):
        existing_bold = TextNode("Already bold", TextType.BOLD)
        plain = TextNode("Plain with `code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter(
            [existing_bold, plain], "`", TextType.CODE
        )
        self.assertEqual(
            new_nodes,
            [
                TextNode("Already bold", TextType.BOLD),
                TextNode("Plain with ", TextType.TEXT),
                TextNode("code", TextType.CODE),
            ],
        )

    def test_unclosed_delimiter_raises_error(self):
        node = TextNode("This has an **unclosed bold tag", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "**", TextType.BOLD)

class TestExtractMarkdown(unittest.TestCase):
    def test_extract_markdown_images_multiple(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)"
        )
        self.assertListEqual(
            [
                ("image", "https://i.imgur.com/zjjcJKZ.png"),
                ("second image", "https://i.imgur.com/3elNhQu.png"),
            ],
            matches,
        )

    def test_extract_markdown_links_multiple(self):
        matches = extract_markdown_links(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertListEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            matches,
        )

    def test_extract_images_ignores_links(self):
        text = "A [link](https://example.com) and an ![img](https://example.com/a.png)"
        self.assertEqual(
            extract_markdown_images(text),
            [("img", "https://example.com/a.png")],
        )

    def test_extract_links_ignores_images(self):
        text = "An ![img](https://example.com/a.png) and a [link](https://example.com)"
        self.assertEqual(
            extract_markdown_links(text),
            [("link", "https://example.com")],
        )

    def test_extract_no_matches(self):
        plain_text = "Just some regular text with [broken link and no url"
        self.assertEqual(extract_markdown_images(plain_text), [])
        self.assertEqual(extract_markdown_links(plain_text), [])

class TestSplitNodesImageAndLink(unittest.TestCase):
    def test_split_images_multiple(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_split_images_leading_and_trailing_text(self):
        node = TextNode(
            "Start text ![cat](https://example.com/cat.png) middle ![dog](https://example.com/dog.png) end text",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("Start text ", TextType.TEXT),
                TextNode("cat", TextType.IMAGE, "https://example.com/cat.png"),
                TextNode(" middle ", TextType.TEXT),
                TextNode("dog", TextType.IMAGE, "https://example.com/dog.png"),
                TextNode(" end text", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_split_images_no_matches_and_non_text_nodes(self):
        plain = TextNode("Just plain text with no images", TextType.TEXT)
        link_node = TextNode("A link", TextType.LINK, "https://example.com")
        new_nodes = split_nodes_image([plain, link_node])
        self.assertListEqual(
            [
                TextNode("Just plain text with no images", TextType.TEXT),
                TextNode("A link", TextType.LINK, "https://example.com"),
            ],
            new_nodes,
        )

    def test_split_links_multiple(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
            ],
            new_nodes,
        )

    def test_split_links_leading_and_trailing_text(self):
        node = TextNode(
            "Before [one](https://a.com) between [two](https://b.com) after",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("Before ", TextType.TEXT),
                TextNode("one", TextType.LINK, "https://a.com"),
                TextNode(" between ", TextType.TEXT),
                TextNode("two", TextType.LINK, "https://b.com"),
                TextNode(" after", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_split_links_no_matches_and_non_text_nodes(self):
        plain = TextNode("Plain text with no links", TextType.TEXT)
        img_node = TextNode("Alt", TextType.IMAGE, "https://example.com/img.png")
        new_nodes = split_nodes_link([plain, img_node])
        self.assertListEqual(
            [
                TextNode("Plain text with no links", TextType.TEXT),
                TextNode("Alt", TextType.IMAGE, "https://example.com/img.png"),
            ],
            new_nodes,
        )

class TestTextToTextNodes(unittest.TestCase):
    def test_text_to_textnodes_all_inline_types(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` "
            "and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) "
            "and a [link](https://boot.dev)"
        )
        nodes = text_to_textnodes(text)
        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image",
                    TextType.IMAGE,
                    "https://i.imgur.com/fJRm4Vk.jpeg",
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            nodes,
        )

    def test_text_to_textnodes_plain_text_only(self):
        nodes = text_to_textnodes("Just plain text with no formatting.")
        self.assertListEqual(
            [TextNode("Just plain text with no formatting.", TextType.TEXT)],
            nodes,
        )

    def test_text_to_textnodes_empty_string(self):
        nodes = text_to_textnodes("")
        self.assertListEqual([], nodes)

    def test_text_to_textnodes_multiple_same_type(self):
        text = "**first** and **second** with `a` and `b`"
        nodes = text_to_textnodes(text)
        self.assertListEqual(
            [
                TextNode("first", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("second", TextType.BOLD),
                TextNode(" with ", TextType.TEXT),
                TextNode("a", TextType.CODE),
                TextNode(" and ", TextType.TEXT),
                TextNode("b", TextType.CODE),
            ],
            nodes,
        )

    def test_text_to_textnodes_unclosed_delimiter_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("This has **unclosed bold text")

if __name__ == "__main__":
    unittest.main()
