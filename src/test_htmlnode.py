import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html_multiple(self):
            node = HTMLNode(
                tag="a",
                value="Click me",
                props={"href": "https://www.google.com", "target": "_blank"},
            )
            self.assertEqual(
                node.props_to_html(),
                ' href="https://www.google.com" target="_blank"',
            )

    def test_props_to_html_none(self):
        node = HTMLNode(tag="p", value="Just text")
        self.assertEqual(node.props_to_html(), "")

    def test_props_to_html_empty(self):
        node = HTMLNode(tag="div", props={})
        self.assertEqual(node.props_to_html(), "")

    def test_values_and_repr(self):
        node = HTMLNode("p", "Hello world")
        self.assertEqual(node.tag, "p")
        self.assertEqual(node.value, "Hello world")
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)
        self.assertEqual(
            repr(node),
            "HTMLNode(p, Hello world, None, None)",
        )

class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(None, "Just raw text")
        self.assertEqual(node.to_html(), "Just raw text")

    def test_leaf_to_html_no_value_raises_error(self):
        node = LeafNode("p", None)
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_repr(self):
        node = LeafNode("p", "Hello", {"class": "greeting"})
        self.assertEqual(
            repr(node),
            "LeafNode(p, Hello, {'class': 'greeting'})",
        )

class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_many_children_and_mixed_nodes(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>",
        )

    def test_to_html_with_props_and_nested_parents(self):
        inner_parent = ParentNode(
            "div",
            [
                LeafNode("a", "Click here", {"href": "https://example.com"}),
            ],
            {"class": "inner"},
        )
        outer_parent = ParentNode(
            "section",
            [
                LeafNode("h1", "Title"),
                inner_parent,
            ],
            {"id": "main", "data-theme": "dark"},
        )
        self.assertEqual(
            outer_parent.to_html(),
            '<section id="main" data-theme="dark"><h1>Title</h1><div class="inner"><a href="https://example.com">Click here</a></div></section>',
        )

    def test_to_html_missing_tag_raises_error(self):
        parent_node = ParentNode(None, [LeafNode("span", "child")])
        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_to_html_missing_children_raises_error(self):
        parent_node = ParentNode("div", None)
        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_to_html_empty_children_list_raises_error(self):
        parent_node = ParentNode("div", [])
        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_parent_repr(self):
        child = LeafNode("p", "hi")
        parent = ParentNode("div", [child], {"class": "box"})
        self.assertEqual(
            repr(parent),
            "ParentNode(div, [LeafNode(p, hi, None)], {'class': 'box'})",
        )

if __name__ == "__main__":
    unittest.main()
